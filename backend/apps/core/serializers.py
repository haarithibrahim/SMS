"""
Serializers for core app.
"""
from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django_otp.plugins.otp_totp.models import TOTPDevice
from .models import User


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model."""
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'full_name', 'role', 
                  'is_active', 'date_joined', 'last_login', 'otp_enabled', 'otp_verified')
        read_only_fields = ('id', 'date_joined', 'last_login', 'otp_verified')

    def get_full_name(self, obj):
        return obj.get_full_name()


class UserCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating users."""
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ('email', 'first_name', 'last_name', 'role', 'password', 'password2')

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password')
        user = User.objects.create(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating users."""
    
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'role', 'is_active')


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for password change."""
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])
    new_password2 = serializers.CharField(required=True)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError({"new_password": "Password fields didn't match."})
        return attrs


class TOTPDeviceSerializer(serializers.ModelSerializer):
    """Serializer for TOTP device (2FA)."""
    qr_code_url = serializers.SerializerMethodField()

    class Meta:
        model = TOTPDevice
        fields = ('id', 'name', 'confirmed', 'qr_code_url')
        read_only_fields = ('id', 'confirmed', 'qr_code_url')

    def get_qr_code_url(self, obj):
        if obj.confirmed:
            return None
        return obj.config_url


