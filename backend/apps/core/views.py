"""
Views for core app (authentication, user management).
"""
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import authenticate
from django_otp.plugins.otp_totp.models import TOTPDevice
from django_otp import login as otp_login, user_has_device
from .models import User
from .serializers import (
    UserSerializer, UserCreateSerializer, UserUpdateSerializer,
    ChangePasswordSerializer, TOTPDeviceSerializer
)


class UserListView(generics.ListAPIView):
    """List all users (admin only)."""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]

    def get_queryset(self):
        queryset = super().get_queryset()
        role = self.request.query_params.get('role', None)
        if role:
            queryset = queryset.filter(role=role)
        return queryset


class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a user."""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return UserUpdateSerializer
        return UserSerializer

    def get_object(self):
        if self.request.user.is_staff:
            return super().get_object()
        # Users can only view/edit their own profile
        return self.request.user


class UserCreateView(generics.CreateAPIView):
    """Create a new user (admin only)."""
    queryset = User.objects.all()
    serializer_class = UserCreateSerializer
    permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]


class CustomTokenObtainPairView(TokenObtainPairView):
    """Custom token obtain view with 2FA support."""
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        
        if response.status_code == 200:
            user = User.objects.get(email=request.data.get('email'))
            
            # Check if 2FA is enabled
            if user.otp_enabled:
                # Return token with 2FA flag
                data = response.data
                data['requires_2fa'] = True
                data['otp_verified'] = user.otp_verified
                
                # If not verified, don't return access token yet
                if not user.otp_verified:
                    data.pop('access', None)
                
                return Response(data, status=status.HTTP_200_OK)
        
        return response


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def verify_2fa(request):
    """Verify 2FA token."""
    token = request.data.get('token')
    
    if not token:
        return Response({'error': 'Token is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    user = request.user
    device = TOTPDevice.objects.filter(user=user, confirmed=True).first()
    
    if not device:
        return Response({'error': 'No 2FA device found'}, status=status.HTTP_400_BAD_REQUEST)
    
    if device.verify_token(token):
        user.otp_verified = True
        user.save()
        otp_login(request, user)
        
        from rest_framework_simplejwt.tokens import RefreshToken
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'otp_verified': True
        }, status=status.HTTP_200_OK)
    
    return Response({'error': 'Invalid token'}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'POST'])
@permission_classes([permissions.IsAuthenticated])
def setup_2fa(request):
    """Setup 2FA for the current user."""
    user = request.user
    
    if request.method == 'GET':
        # Check if device exists
        device = TOTPDevice.objects.filter(user=user).first()
        if device:
            serializer = TOTPDeviceSerializer(device)
            return Response(serializer.data)
        return Response({'message': 'No 2FA device found'}, status=status.HTTP_404_NOT_FOUND)
    
    elif request.method == 'POST':
        # Create new device
        device, created = TOTPDevice.objects.get_or_create(
            user=user,
            defaults={'name': 'default'}
        )
        
        if not created:
            return Response({'error': '2FA device already exists'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = TOTPDeviceSerializer(device)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def confirm_2fa(request):
    """Confirm 2FA device with token."""
    token = request.data.get('token')
    
    if not token:
        return Response({'error': 'Token is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    user = request.user
    device = TOTPDevice.objects.filter(user=user, confirmed=False).first()
    
    if not device:
        return Response({'error': 'No unconfirmed 2FA device found'}, status=status.HTTP_400_BAD_REQUEST)
    
    if device.verify_token(token):
        device.confirmed = True
        device.save()
        
        user.otp_enabled = True
        user.save()
        
        return Response({'message': '2FA enabled successfully'}, status=status.HTTP_200_OK)
    
    return Response({'error': 'Invalid token'}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def change_password(request):
    """Change user password."""
    serializer = ChangePasswordSerializer(data=request.data)
    
    if serializer.is_valid():
        user = request.user
        if not user.check_password(serializer.validated_data['old_password']):
            return Response({'error': 'Incorrect old password'}, status=status.HTTP_400_BAD_REQUEST)
        
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        return Response({'message': 'Password changed successfully'}, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def current_user(request):
    """Get current authenticated user."""
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


