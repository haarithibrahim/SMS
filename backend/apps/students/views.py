"""
Views for students app.
"""
from rest_framework import generics, viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from django.utils import timezone
from datetime import datetime, timedelta
from apps.core.permissions import IsStaffOrAbove, IsAdminOrPrincipal, IsOwnerOrStaff
from .models import (
    Student, Document, Attendance, LeaveRequest,
    StudentApplication, TransferRequest, BehaviorIncident,
    HomeBasedLearning, IEP, StudentCase, CaseNote, Caseload
)
from .serializers import (
    StudentSerializer, StudentCreateSerializer, StudentListSerializer,
    DocumentSerializer, DocumentCreateSerializer,
    AttendanceSerializer, LeaveRequestSerializer,
    StudentApplicationSerializer, TransferRequestSerializer,
    BehaviorIncidentSerializer, HomeBasedLearningSerializer,
    IEPSerializer, StudentCaseSerializer, CaseNoteSerializer,
    CaseloadSerializer
)


class StudentViewSet(viewsets.ModelViewSet):
    """ViewSet for Student model."""
    queryset = Student.objects.all()
    permission_classes = [IsAuthenticated, IsStaffOrAbove]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'programme', 'level', 'gender']
    search_fields = ['student_id', 'first_name', 'last_name', 'email']
    ordering_fields = ['created_at', 'admission_date', 'student_id']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return StudentCreateSerializer
        elif self.action == 'list':
            return StudentListSerializer
        return StudentSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Parents can only see their own children
        if user.role == 'parent':
            queryset = queryset.filter(
                Q(parent_guardian_1=user) | Q(parent_guardian_2=user)
            )
        
        return queryset
    
    @action(detail=True, methods=['get'])
    def documents(self, request, pk=None):
        """Get all documents for a student."""
        student = self.get_object()
        user = request.user
        
        # Check access
        if user.role == 'parent':
            if student.parent_guardian_1 != user and student.parent_guardian_2 != user:
                return Response({'error': 'Access denied'}, status=status.HTTP_403_FORBIDDEN)
        
        documents = student.documents.all()
        
        # Filter private documents for parents
        if user.role == 'parent':
            documents = documents.filter(is_private=False)
        
        serializer = DocumentSerializer(documents, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def attendance(self, request, pk=None):
        """Get attendance records for a student."""
        student = self.get_object()
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        attendances = student.attendances.all()
        
        if start_date:
            attendances = attendances.filter(date__gte=start_date)
        if end_date:
            attendances = attendances.filter(date__lte=end_date)
        
        serializer = AttendanceSerializer(attendances, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def leave_requests(self, request, pk=None):
        """Get leave requests for a student."""
        student = self.get_object()
        leave_requests = student.leave_requests.all()
        serializer = LeaveRequestSerializer(leave_requests, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def statistics(self, request, pk=None):
        """Get statistics for a student."""
        student = self.get_object()
        
        # Calculate attendance statistics
        today = timezone.now().date()
        start_of_month = today.replace(day=1)
        
        monthly_attendances = student.attendances.filter(date__gte=start_of_month)
        present_count = monthly_attendances.filter(status='present').count()
        absent_count = monthly_attendances.filter(status='absent').count()
        late_count = monthly_attendances.filter(status='late').count()
        mc_count = monthly_attendances.filter(status='mc').count()
        total_count = monthly_attendances.count()
        
        attendance_rate = (present_count / total_count * 100) if total_count > 0 else 0
        
        # Count documents
        document_count = student.documents.count()
        
        # Count leave requests
        leave_requests_count = student.leave_requests.filter(status='pending').count()
        
        return Response({
            'attendance': {
                'total': total_count,
                'present': present_count,
                'absent': absent_count,
                'late': late_count,
                'mc': mc_count,
                'attendance_rate': round(attendance_rate, 2)
            },
            'documents': document_count,
            'pending_leave_requests': leave_requests_count
        })


class DocumentViewSet(viewsets.ModelViewSet):
    """ViewSet for Document model."""
    queryset = Document.objects.all()
    permission_classes = [IsAuthenticated, IsStaffOrAbove]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['document_type', 'student', 'is_private']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'title']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return DocumentCreateSerializer
        return DocumentSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Parents can only see their own children's documents
        if user.role == 'parent':
            queryset = queryset.filter(
                Q(student__parent_guardian_1=user) | Q(student__parent_guardian_2=user),
                is_private=False
            )
        
        return queryset


class AttendanceViewSet(viewsets.ModelViewSet):
    """ViewSet for Attendance model."""
    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer
    permission_classes = [IsAuthenticated, IsStaffOrAbove]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['student', 'status', 'date']
    ordering_fields = ['date', 'created_at']
    ordering = ['-date']
    
    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


class LeaveRequestViewSet(viewsets.ModelViewSet):
    """ViewSet for LeaveRequest model."""
    queryset = LeaveRequest.objects.all()
    serializer_class = LeaveRequestSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['student', 'status', 'leave_type']
    ordering_fields = ['created_at', 'start_date']
    ordering = ['-created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Parents can only see their own children's leave requests
        if user.role == 'parent':
            queryset = queryset.filter(
                Q(student__parent_guardian_1=user) | Q(student__parent_guardian_2=user)
            )
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(submitted_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve a leave request."""
        leave_request = self.get_object()
        
        if not request.user.role in ['admin', 'principal', 'staff']:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        if leave_request.status != 'pending':
            return Response({'error': 'Leave request is not pending'}, status=status.HTTP_400_BAD_REQUEST)
        
        leave_request.status = 'approved'
        leave_request.approved_by = request.user
        leave_request.approval_date = timezone.now()
        leave_request.approval_notes = request.data.get('notes', '')
        leave_request.save()
        
        serializer = self.get_serializer(leave_request)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject a leave request."""
        leave_request = self.get_object()
        
        if not request.user.role in ['admin', 'principal', 'staff']:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        if leave_request.status != 'pending':
            return Response({'error': 'Leave request is not pending'}, status=status.HTTP_400_BAD_REQUEST)
        
        leave_request.status = 'rejected'
        leave_request.approved_by = request.user
        leave_request.approval_date = timezone.now()
        leave_request.approval_notes = request.data.get('notes', '')
        leave_request.save()
        
        serializer = self.get_serializer(leave_request)
        return Response(serializer.data)


class StudentApplicationViewSet(viewsets.ModelViewSet):
    """ViewSet for StudentApplication model."""
    queryset = StudentApplication.objects.all()
    serializer_class = StudentApplicationSerializer
    permission_classes = [IsAuthenticated, IsStaffOrAbove]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'programme_applied', 'level_applied']
    search_fields = ['application_number', 'first_name', 'last_name', 'parent_guardian_email']
    ordering_fields = ['application_date', 'created_at']
    ordering = ['-application_date']
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve an application."""
        application = self.get_object()
        
        if not request.user.role in ['admin', 'principal']:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        if application.status != 'submitted' and application.status != 'under_review':
            return Response({'error': 'Application cannot be approved in current status'}, status=status.HTTP_400_BAD_REQUEST)
        
        application.status = 'accepted'
        application.processed_by = request.user
        application.processed_date = timezone.now()
        application.decision_notes = request.data.get('notes', '')
        application.save()
        
        serializer = self.get_serializer(application)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject an application."""
        application = self.get_object()
        
        if not request.user.role in ['admin', 'principal']:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        application.status = 'rejected'
        application.processed_by = request.user
        application.processed_date = timezone.now()
        application.decision_notes = request.data.get('notes', '')
        application.save()
        
        serializer = self.get_serializer(application)
        return Response(serializer.data)


class TransferRequestViewSet(viewsets.ModelViewSet):
    """ViewSet for TransferRequest model."""
    queryset = TransferRequest.objects.all()
    serializer_class = TransferRequestSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['student', 'status', 'transfer_type']
    ordering_fields = ['created_at', 'requested_date']
    ordering = ['-created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Parents can only see their own children's transfer requests
        if user.role == 'parent':
            queryset = queryset.filter(
                Q(student__parent_guardian_1=user) | Q(student__parent_guardian_2=user)
            )
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(submitted_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve a transfer request."""
        transfer_request = self.get_object()
        
        if not request.user.role in ['admin', 'principal']:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        if transfer_request.status != 'pending':
            return Response({'error': 'Transfer request is not pending'}, status=status.HTTP_400_BAD_REQUEST)
        
        transfer_request.status = 'approved'
        transfer_request.approved_by = request.user
        transfer_request.approval_date = timezone.now()
        transfer_request.approval_notes = request.data.get('notes', '')
        transfer_request.save()
        
        serializer = self.get_serializer(transfer_request)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def update_progress(self, request, pk=None):
        """Update transfer progress."""
        transfer_request = self.get_object()
        
        if not request.user.role in ['admin', 'principal', 'staff']:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        current_step = request.data.get('current_step', '')
        progress_notes = request.data.get('progress_notes', '')
        
        if current_step:
            transfer_request.current_step = current_step
        if progress_notes:
            transfer_request.progress_notes += f"\n{timezone.now().strftime('%Y-%m-%d %H:%M')}: {progress_notes}"
        
        transfer_request.save()
        
        serializer = self.get_serializer(transfer_request)
        return Response(serializer.data)


# Phase 3: Student Development & Case Management Views


class BehaviorIncidentViewSet(viewsets.ModelViewSet):
    """ViewSet for BehaviorIncident model."""
    queryset = BehaviorIncident.objects.all()
    serializer_class = BehaviorIncidentSerializer
    permission_classes = [IsAuthenticated, IsStaffOrAbove]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['student', 'severity', 'status']
    ordering_fields = ['incident_date', 'created_at']
    ordering = ['-incident_date']
    
    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def review(self, request, pk=None):
        """Review and update a behavior incident."""
        incident = self.get_object()
        
        if not request.user.role in ['admin', 'principal', 'social_worker', 'caseload_coordinator']:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        incident.reviewed_by = request.user
        incident.review_date = timezone.now()
        incident.review_notes = request.data.get('notes', '')
        incident.status = request.data.get('status', incident.status)
        incident.save()
        
        serializer = self.get_serializer(incident)
        return Response(serializer.data)


class HomeBasedLearningViewSet(viewsets.ModelViewSet):
    """ViewSet for HomeBasedLearning model."""
    queryset = HomeBasedLearning.objects.all()
    serializer_class = HomeBasedLearningSerializer
    permission_classes = [IsAuthenticated, IsStaffOrAbove]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['student', 'status']
    ordering_fields = ['start_date', 'created_at']
    ordering = ['-start_date']
    
    def perform_create(self, serializer):
        serializer.save(assigned_by=self.request.user)


class IEPViewSet(viewsets.ModelViewSet):
    """ViewSet for IEP model."""
    queryset = IEP.objects.all()
    serializer_class = IEPSerializer
    permission_classes = [IsAuthenticated, IsStaffOrAbove]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['student', 'status']
    ordering_fields = ['start_date', 'created_at']
    ordering = ['-start_date']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Parents can only see their own children's IEPs
        if user.role == 'parent':
            queryset = queryset.filter(
                Q(student__parent_guardian_1=user) | Q(student__parent_guardian_2=user)
            )
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def update_progress(self, request, pk=None):
        """Update IEP progress data."""
        iep = self.get_object()
        
        progress_data = request.data.get('progress_data', {})
        assessment_results = request.data.get('assessment_results', {})
        
        if progress_data:
            iep.progress_data.update(progress_data)
        if assessment_results:
            iep.assessment_results.update(assessment_results)
        
        iep.save()
        
        serializer = self.get_serializer(iep)
        return Response(serializer.data)


class StudentCaseViewSet(viewsets.ModelViewSet):
    """ViewSet for StudentCase model."""
    queryset = StudentCase.objects.all()
    serializer_class = StudentCaseSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['student', 'tier', 'status', 'assigned_to']
    ordering_fields = ['opened_date', 'created_at']
    ordering = ['-opened_date']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Filter by access control
        if user.role == 'parent':
            # Parents can only see cases for their children
            queryset = queryset.filter(
                Q(student__parent_guardian_1=user) | Q(student__parent_guardian_2=user)
            )
        elif user.role == 'caseload_coordinator':
            # Caseload coordinators see all cases they have access to
            queryset = queryset.filter(
                Q(visible_to=user) | Q(triaged_by=user) | Q(assigned_to=user) | Q(case_team=user)
            ).distinct()
        elif user.role in ['social_worker', 'teacher', 'staff']:
            # Social workers/teachers see cases they're assigned to or have access to
            queryset = queryset.filter(
                Q(visible_to=user) | Q(assigned_to=user) | Q(case_team=user)
            ).distinct()
        
        return queryset
    
    def perform_create(self, serializer):
        # Generate case number if not provided
        if not serializer.validated_data.get('case_number'):
            last_case = StudentCase.objects.order_by('-case_number').first()
            if last_case:
                try:
                    last_num = int(last_case.case_number.split('-')[-1])
                    case_number = f"CASE-{last_num + 1:06d}"
                except:
                    case_number = "CASE-000001"
            else:
                case_number = "CASE-000001"
            serializer.validated_data['case_number'] = case_number
        
        serializer.save(referred_by=self.request.user, last_activity_date=timezone.now())
    
    @action(detail=True, methods=['post'])
    def triage(self, request, pk=None):
        """Triage a case (assign tier and assign to appropriate staff)."""
        case = self.get_object()
        
        if not request.user.role == 'caseload_coordinator':
            return Response({'error': 'Only caseload coordinators can triage cases'}, 
                          status=status.HTTP_403_FORBIDDEN)
        
        tier = request.data.get('tier')
        assigned_to_id = request.data.get('assigned_to')
        triage_notes = request.data.get('notes', '')
        
        if tier:
            case.tier = tier
        if assigned_to_id:
            case.assigned_to_id = assigned_to_id
            case.assignment_date = timezone.now()
            case.status = 'assigned'
        
        case.triaged_by = request.user
        case.triage_date = timezone.now()
        case.triage_notes = triage_notes
        case.status = 'assigned' if assigned_to_id else 'triage'
        case.last_activity_date = timezone.now()
        case.save()
        
        serializer = self.get_serializer(case)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def add_note(self, request, pk=None):
        """Add a note to a case."""
        case = self.get_object()
        
        note_text = request.data.get('note', '')
        note_type = request.data.get('note_type', '')
        
        if not note_text:
            return Response({'error': 'Note text is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        case_note = CaseNote.objects.create(
            case=case,
            note=note_text,
            note_type=note_type,
            created_by=request.user
        )
        
        case.last_activity_date = timezone.now()
        case.save()
        
        serializer = CaseNoteSerializer(case_note)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['get'])
    def notes(self, request, pk=None):
        """Get all notes for a case."""
        case = self.get_object()
        notes = case.case_notes.all()
        serializer = CaseNoteSerializer(notes, many=True)
        return Response(serializer.data)


class CaseloadViewSet(viewsets.ModelViewSet):
    """ViewSet for Caseload model."""
    queryset = Caseload.objects.all()
    serializer_class = CaseloadSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['coordinator', 'is_active']
    ordering_fields = ['created_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Filter by access control
        if user.role == 'caseload_coordinator':
            # Coordinators see their own caseloads
            queryset = queryset.filter(Q(coordinator=user) | Q(visible_to=user)).distinct()
        else:
            # Others see caseloads they have access to
            queryset = queryset.filter(visible_to=user)
        
        return queryset
    
    def perform_create(self, serializer):
        if not self.request.user.role == 'caseload_coordinator':
            return Response({'error': 'Only caseload coordinators can create caseloads'}, 
                          status=status.HTTP_403_FORBIDDEN)
        serializer.save(coordinator=self.request.user)

