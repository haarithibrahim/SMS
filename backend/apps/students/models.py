"""
Student management models.
"""
from django.db import models
from django.core.validators import FileExtensionValidator
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from apps.core.models import User
import uuid


class Student(models.Model):
    """Student information model."""
    
    class Gender(models.TextChoices):
        MALE = 'male', _('Male')
        FEMALE = 'female', _('Female')
        OTHER = 'other', _('Other')
    
    class Status(models.TextChoices):
        ACTIVE = 'active', _('Active')
        INACTIVE = 'inactive', _('Inactive')
        TRANSFERRED = 'transferred', _('Transferred')
        GRADUATED = 'graduated', _('Graduated')
        WITHDRAWN = 'withdrawn', _('Withdrawn')
    
    # Basic Information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student_id = models.CharField(max_length=50, unique=True, help_text=_('Unique student identifier'))
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=Gender.choices)
    nationality = models.CharField(max_length=100, blank=True)
    race = models.CharField(max_length=50, blank=True)
    
    # Contact Information
    address = models.TextField(blank=True)
    postal_code = models.CharField(max_length=10, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    
    # Academic Information
    admission_date = models.DateField(null=True, blank=True)
    programme = models.CharField(max_length=100, blank=True, help_text=_('Programme/Level'))
    level = models.CharField(max_length=50, blank=True)
    form_teacher = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='students',
        limit_choices_to={'role__in': ['teacher', 'staff']}
    )
    
    # Status
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    
    # Medical Information
    medical_conditions = models.TextField(blank=True, help_text=_('Known medical conditions'))
    allergies = models.TextField(blank=True)
    medications = models.TextField(blank=True)
    emergency_contact_name = models.CharField(max_length=150, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    emergency_contact_relation = models.CharField(max_length=50, blank=True)
    
    # Parent/Guardian Information
    parent_guardian_1 = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='children_as_guardian_1',
        limit_choices_to={'role': 'parent'}
    )
    parent_guardian_2 = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='children_as_guardian_2',
        limit_choices_to={'role': 'parent'}
    )
    
    # Metadata
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_students',
        limit_choices_to={'role__in': ['admin', 'staff', 'principal']}
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['student_id']),
            models.Index(fields=['status']),
            models.Index(fields=['programme', 'level']),
        ]
    
    def __str__(self):
        return f"{self.student_id} - {self.get_full_name()}"
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
    
    @property
    def age(self):
        """Calculate student age."""
        if self.date_of_birth:
            today = timezone.now().date()
            return today.year - self.date_of_birth.year - (
                (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
            )
        return None


class Document(models.Model):
    """Document storage model for students."""
    
    class DocumentType(models.TextChoices):
        MEDICAL = 'medical', _('Medical Document')
        ITP = 'itp', _('ITP Document')
        FEM_NOTES = 'fem_notes', _('FEM Notes')
        PSYCHOLOGICAL = 'psychological', _('Psychological Report')
        ASD_DIAGNOSTIC = 'asd_diagnostic', _('ASD Diagnostic Report')
        PROGRESS_REVIEW = 'progress_review', _('Progress Review')
        CASE_RECORD = 'case_record', _('Case Record')
        MC = 'mc', _('Medical Certificate')
        LEAVE_FORM = 'leave_form', _('Leave Form')
        APPLICATION = 'application', _('Application Document')
        TRANSFER = 'transfer', _('Transfer Document')
        OTHER = 'other', _('Other')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=50, choices=DocumentType.choices)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    file = models.FileField(
        upload_to='documents/%Y/%m/%d/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png'])]
    )
    file_size = models.PositiveIntegerField(null=True, blank=True, help_text=_('File size in bytes'))
    
    # Access Control
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Visibility
    is_private = models.BooleanField(default=False, help_text=_('Private documents not visible to parents'))
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['student', 'document_type']),
            models.Index(fields=['student', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.student}"
    
    def save(self, *args, **kwargs):
        if self.file:
            self.file_size = self.file.size
        super().save(*args, **kwargs)


class ITPDocument(models.Model):
    """ITP (Individual Transition Plan) document tracking."""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='itp_documents')
    document = models.OneToOneField(Document, on_delete=models.CASCADE, related_name='itp')
    review_date = models.DateField(null=True, blank=True)
    next_review_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"ITP - {self.student}"


class Attendance(models.Model):
    """Attendance tracking model."""
    
    class Status(models.TextChoices):
        PRESENT = 'present', _('Present')
        ABSENT = 'absent', _('Absent')
        LATE = 'late', _('Late')
        EXCUSED = 'excused', _('Excused')
        MC = 'mc', _('Medical Certificate')
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PRESENT)
    remarks = models.TextField(blank=True)
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date', 'student']
        unique_together = ['student', 'date']
        indexes = [
            models.Index(fields=['student', 'date']),
            models.Index(fields=['date', 'status']),
        ]
    
    def __str__(self):
        return f"{self.student} - {self.date} - {self.status}"


class LeaveRequest(models.Model):
    """Leave of absence request model."""
    
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        APPROVED = 'approved', _('Approved')
        REJECTED = 'rejected', _('Rejected')
        CANCELLED = 'cancelled', _('Cancelled')
    
    class LeaveType(models.TextChoices):
        LEAVE_OF_ABSENCE = 'leave_of_absence', _('Leave of Absence')
        MEDICAL_CERTIFICATE = 'medical_certificate', _('Medical Certificate')
        EMERGENCY = 'emergency', _('Emergency')
        OTHER = 'other', _('Other')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='leave_requests')
    leave_type = models.CharField(max_length=30, choices=LeaveType.choices)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    
    # MC Information
    medical_certificate = models.ForeignKey(
        Document,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='leave_requests',
        limit_choices_to={'document_type': 'mc'}
    )
    
    # Approval
    submitted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='submitted_leave_requests',
        limit_choices_to={'role__in': ['parent', 'staff', 'admin']}
    )
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_leave_requests',
        limit_choices_to={'role__in': ['admin', 'principal', 'staff']}
    )
    approval_date = models.DateTimeField(null=True, blank=True)
    approval_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['student', 'status']),
            models.Index(fields=['status', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.student} - {self.leave_type} - {self.start_date}"
    
    @property
    def duration_days(self):
        """Calculate leave duration in days."""
        return (self.end_date - self.start_date).days + 1


class StudentApplication(models.Model):
    """New student application tracking."""
    
    class Status(models.TextChoices):
        SUBMITTED = 'submitted', _('Submitted')
        UNDER_REVIEW = 'under_review', _('Under Review')
        INTERVIEW_SCHEDULED = 'interview_scheduled', _('Interview Scheduled')
        INTERVIEW_COMPLETED = 'interview_completed', _('Interview Completed')
        OFFERED = 'offered', _('Offer Made')
        ACCEPTED = 'accepted', _('Accepted')
        REJECTED = 'rejected', _('Rejected')
        WITHDRAWN = 'withdrawn', _('Withdrawn')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application_number = models.CharField(max_length=50, unique=True)
    
    # Applicant Information
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=Student.Gender.choices)
    nationality = models.CharField(max_length=100, blank=True)
    
    # Contact Information
    parent_guardian_name = models.CharField(max_length=150)
    parent_guardian_email = models.EmailField()
    parent_guardian_phone = models.CharField(max_length=20)
    address = models.TextField(blank=True)
    
    # Application Details
    programme_applied = models.CharField(max_length=100)
    level_applied = models.CharField(max_length=50)
    application_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.SUBMITTED)
    
    # Additional Information
    previous_school = models.CharField(max_length=255, blank=True)
    special_needs = models.TextField(blank=True)
    additional_notes = models.TextField(blank=True)
    
    # Processing
    processed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='processed_applications',
        limit_choices_to={'role__in': ['admin', 'principal', 'staff']}
    )
    processed_date = models.DateTimeField(null=True, blank=True)
    decision_notes = models.TextField(blank=True)
    
    # If accepted, link to student record
    student = models.ForeignKey(
        Student,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='application'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-application_date']
        indexes = [
            models.Index(fields=['application_number']),
            models.Index(fields=['status', '-application_date']),
        ]
    
    def __str__(self):
        return f"{self.application_number} - {self.get_full_name()}"
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()


class TransferRequest(models.Model):
    """Student transfer request tracking."""
    
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        APPROVED = 'approved', _('Approved')
        REJECTED = 'rejected', _('Rejected')
        IN_PROGRESS = 'in_progress', _('In Progress')
        COMPLETED = 'completed', _('Completed')
        CANCELLED = 'cancelled', _('Cancelled')
    
    class TransferType(models.TextChoices):
        TO_ANOTHER_SCHOOL = 'to_another_school', _('Transfer to Another School')
        FROM_ANOTHER_SCHOOL = 'from_another_school', _('Transfer from Another School')
        INTERNAL_TRANSFER = 'internal_transfer', _('Internal Programme/Level Transfer')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='transfer_requests')
    transfer_type = models.CharField(max_length=30, choices=TransferType.choices)
    requested_date = models.DateField(auto_now_add=True)
    effective_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    
    # Transfer Details
    reason = models.TextField()
    destination_school = models.CharField(max_length=255, blank=True)
    destination_programme = models.CharField(max_length=100, blank=True)
    destination_level = models.CharField(max_length=50, blank=True)
    
    # Documents
    transfer_documents = models.ManyToManyField(
        Document,
        blank=True,
        related_name='transfer_requests',
        limit_choices_to={'document_type': 'transfer'}
    )
    
    # Progress Tracking
    current_step = models.CharField(max_length=100, blank=True, help_text=_('Current step in transfer process'))
    progress_notes = models.TextField(blank=True)
    
    # Approval
    submitted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='submitted_transfers',
        limit_choices_to={'role__in': ['parent', 'staff', 'admin']}
    )
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_transfers',
        limit_choices_to={'role__in': ['admin', 'principal']}
    )
    approval_date = models.DateTimeField(null=True, blank=True)
    approval_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['student', 'status']),
            models.Index(fields=['status', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.student} - {self.transfer_type} - {self.status}"


# Phase 3: Student Development & Case Management Models


class BehaviorIncident(models.Model):
    """Behavior tracking and intervention strategies."""
    
    class Severity(models.TextChoices):
        LOW = 'low', _('Low')
        MEDIUM = 'medium', _('Medium')
        HIGH = 'high', _('High')
        CRITICAL = 'critical', _('Critical')
    
    class Status(models.TextChoices):
        OPEN = 'open', _('Open')
        IN_PROGRESS = 'in_progress', _('In Progress')
        RESOLVED = 'resolved', _('Resolved')
        CLOSED = 'closed', _('Closed')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='behavior_incidents')
    incident_date = models.DateTimeField()
    severity = models.CharField(max_length=20, choices=Severity.choices, default=Severity.MEDIUM)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    
    # Incident Details
    description = models.TextField()
    location = models.CharField(max_length=255, blank=True)
    witnesses = models.TextField(blank=True)
    actions_taken = models.TextField(blank=True)
    
    # Intervention Strategy
    intervention_strategy = models.TextField(blank=True, help_text=_('Intervention strategy implemented'))
    follow_up_required = models.BooleanField(default=False)
    follow_up_date = models.DateField(null=True, blank=True)
    follow_up_notes = models.TextField(blank=True)
    
    # Recording
    recorded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='recorded_incidents',
        limit_choices_to={'role__in': ['teacher', 'staff', 'admin', 'principal', 'social_worker']}
    )
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_incidents',
        limit_choices_to={'role__in': ['admin', 'principal', 'social_worker', 'caseload_coordinator']}
    )
    review_date = models.DateTimeField(null=True, blank=True)
    review_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-incident_date']
        indexes = [
            models.Index(fields=['student', 'status']),
            models.Index(fields=['student', '-incident_date']),
            models.Index(fields=['severity', 'status']),
        ]
    
    def __str__(self):
        return f"{self.student} - {self.incident_date.date()} - {self.severity}"


class HomeBasedLearning(models.Model):
    """Home-based learning monitoring."""
    
    class Status(models.TextChoices):
        ACTIVE = 'active', _('Active')
        COMPLETED = 'completed', _('Completed')
        SUSPENDED = 'suspended', _('Suspended')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='hbl_sessions')
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    
    # HBL Details
    reason = models.TextField(help_text=_('Reason for home-based learning'))
    learning_plan = models.TextField(blank=True, help_text=_('Learning plan for HBL period'))
    contact_schedule = models.TextField(blank=True, help_text=_('Schedule for parent/guardian contact'))
    
    # Monitoring
    attendance_records = models.TextField(blank=True, help_text=_('Attendance records during HBL'))
    progress_notes = models.TextField(blank=True)
    completion_date = models.DateField(null=True, blank=True)
    completion_notes = models.TextField(blank=True)
    
    # Assignment
    assigned_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='assigned_hbl_sessions',
        limit_choices_to={'role__in': ['admin', 'principal', 'staff', 'teacher', 'social_worker']}
    )
    monitored_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='monitored_hbl_sessions',
        limit_choices_to={'role__in': ['teacher', 'staff', 'social_worker']}
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-start_date']
        indexes = [
            models.Index(fields=['student', 'status']),
            models.Index(fields=['status', '-start_date']),
        ]
    
    def __str__(self):
        return f"{self.student} - HBL {self.start_date} - {self.status}"
    
    @property
    def duration_days(self):
        """Calculate HBL duration in days."""
        if self.end_date:
            return (self.end_date - self.start_date).days + 1
        return None


class IEP(models.Model):
    """Individual Education Plan (IEP) data tracking and analysis."""
    
    class Status(models.TextChoices):
        DRAFT = 'draft', _('Draft')
        ACTIVE = 'active', _('Active')
        REVIEW = 'review', _('Under Review')
        ARCHIVED = 'archived', _('Archived')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='ieps')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    
    # IEP Dates
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    review_date = models.DateField(null=True, blank=True)
    next_review_date = models.DateField(null=True, blank=True)
    
    # IEP Goals and Objectives
    goals = models.JSONField(default=list, help_text=_('List of IEP goals'))
    objectives = models.JSONField(default=list, help_text=_('List of specific objectives'))
    accommodations = models.JSONField(default=list, help_text=_('List of accommodations'))
    modifications = models.JSONField(default=list, help_text=_('List of modifications'))
    
    # Progress Tracking
    progress_data = models.JSONField(default=dict, help_text=_('Progress tracking data'))
    assessment_results = models.JSONField(default=dict, help_text=_('Assessment results and analysis'))
    
    # Team Members
    team_members = models.ManyToManyField(
        User,
        blank=True,
        related_name='iep_team_memberships',
        limit_choices_to={'role__in': ['teacher', 'staff', 'admin', 'principal', 'social_worker', 'caseload_coordinator']}
    )
    
    # Assignment
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_ieps',
        limit_choices_to={'role__in': ['admin', 'principal', 'staff', 'teacher', 'caseload_coordinator']}
    )
    coordinator = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='coordinated_ieps',
        limit_choices_to={'role__in': ['caseload_coordinator', 'teacher', 'staff']}
    )
    
    # Notes
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-start_date']
        indexes = [
            models.Index(fields=['student', 'status']),
            models.Index(fields=['status', '-start_date']),
        ]
    
    def __str__(self):
        return f"{self.student} - IEP {self.start_date} - {self.status}"


class StudentCase(models.Model):
    """Case management system for tracking individual student cases."""
    
    class Tier(models.TextChoices):
        TIER_1 = 'tier_1', _('Tier 1 - Universal Support')
        TIER_2 = 'tier_2', _('Tier 2 - Targeted Support')
        TIER_3 = 'tier_3', _('Tier 3 - Intensive Support')
    
    class Status(models.TextChoices):
        OPEN = 'open', _('Open')
        TRIAGE = 'triage', _('Under Triage')
        ASSIGNED = 'assigned', _('Assigned')
        IN_PROGRESS = 'in_progress', _('In Progress')
        ON_HOLD = 'on_hold', _('On Hold')
        CLOSED = 'closed', _('Closed')
        ARCHIVED = 'archived', _('Archived')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='cases')
    case_number = models.CharField(max_length=50, unique=True)
    tier = models.CharField(max_length=20, choices=Tier.choices, default=Tier.TIER_1)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    
    # Case Information
    title = models.CharField(max_length=255)
    description = models.TextField()
    referral_reason = models.TextField(blank=True, help_text=_('Reason for referral'))
    priority = models.CharField(max_length=20, choices=BehaviorIncident.Severity.choices, default=BehaviorIncident.Severity.MEDIUM)
    
    # Dates
    opened_date = models.DateField(auto_now_add=True)
    closed_date = models.DateField(null=True, blank=True)
    last_activity_date = models.DateTimeField(null=True, blank=True)
    
    # Triage and Assignment
    referred_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='referred_cases',
        limit_choices_to={'role__in': ['teacher', 'staff', 'admin', 'principal', 'parent']}
    )
    triaged_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='triaged_cases',
        limit_choices_to={'role': 'caseload_coordinator'}
    )
    triage_date = models.DateTimeField(null=True, blank=True)
    triage_notes = models.TextField(blank=True)
    
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_cases',
        limit_choices_to={'role__in': ['social_worker', 'caseload_coordinator', 'teacher', 'staff']}
    )
    assignment_date = models.DateTimeField(null=True, blank=True)
    
    # Case Team
    case_team = models.ManyToManyField(
        User,
        blank=True,
        related_name='case_team_memberships',
        limit_choices_to={'role__in': ['teacher', 'staff', 'admin', 'principal', 'social_worker', 'caseload_coordinator']}
    )
    
    # Access Control
    visible_to = models.ManyToManyField(
        User,
        blank=True,
        related_name='visible_cases',
        help_text=_('Users with access to view this case')
    )
    
    # Related Documents and Records
    related_documents = models.ManyToManyField(Document, blank=True, related_name='cases')
    related_ieps = models.ManyToManyField(IEP, blank=True, related_name='cases')
    related_behavior_incidents = models.ManyToManyField(BehaviorIncident, blank=True, related_name='cases')
    
    # Notes and Updates
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-opened_date']
        indexes = [
            models.Index(fields=['student', 'status']),
            models.Index(fields=['status', '-opened_date']),
            models.Index(fields=['tier', 'status']),
            models.Index(fields=['assigned_to', 'status']),
        ]
    
    def __str__(self):
        return f"{self.case_number} - {self.student} - {self.tier}"


class CaseNote(models.Model):
    """Notes and updates for student cases."""
    case = models.ForeignKey(StudentCase, on_delete=models.CASCADE, related_name='case_notes')
    note = models.TextField()
    note_type = models.CharField(max_length=50, blank=True, help_text=_('Type of note: progress, meeting, intervention, etc.'))
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['case', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.case.case_number} - Note {self.created_at}"


class Caseload(models.Model):
    """Caseload depository for managing student caseloads."""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    coordinator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='caseloads',
        limit_choices_to={'role': 'caseload_coordinator'}
    )
    name = models.CharField(max_length=255, help_text=_('Caseload name/identifier'))
    description = models.TextField(blank=True)
    
    # Students in caseload
    students = models.ManyToManyField(Student, blank=True, related_name='caseloads')
    cases = models.ManyToManyField(StudentCase, blank=True, related_name='caseloads')
    
    # Access Control
    visible_to = models.ManyToManyField(
        User,
        blank=True,
        related_name='visible_caseloads',
        help_text=_('Users with access to view this caseload')
    )
    
    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['coordinator', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} - {self.coordinator}"

