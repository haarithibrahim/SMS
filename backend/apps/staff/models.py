"""
Staff management models.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from apps.core.models import User
import uuid


class Staff(models.Model):
    """Staff information model."""
    
    class Gender(models.TextChoices):
        MALE = 'male', _('Male')
        FEMALE = 'female', _('Female')
        OTHER = 'other', _('Other')
    
    class EmploymentType(models.TextChoices):
        FULL_TIME = 'full_time', _('Full Time')
        PART_TIME = 'part_time', _('Part Time')
        CONTRACT = 'contract', _('Contract')
        TEMPORARY = 'temporary', _('Temporary')
        INTERN = 'intern', _('Intern')
    
    class Status(models.TextChoices):
        ACTIVE = 'active', _('Active')
        INACTIVE = 'inactive', _('Inactive')
        ON_LEAVE = 'on_leave', _('On Leave')
        TERMINATED = 'terminated', _('Terminated')
    
    # Basic Information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    staff_id = models.CharField(max_length=50, unique=True, help_text=_('Unique staff identifier'))
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='staff_profile',
        null=True,
        blank=True,
        help_text=_('Link to user account if exists')
    )
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=Gender.choices, blank=True)
    nationality = models.CharField(max_length=100, blank=True)
    race = models.CharField(max_length=50, blank=True)
    
    # Contact Information
    address = models.TextField(blank=True)
    postal_code = models.CharField(max_length=10, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    emergency_contact_name = models.CharField(max_length=150, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    emergency_contact_relation = models.CharField(max_length=50, blank=True)
    
    # Employment Information
    employment_start_date = models.DateField(help_text=_('Employment start date'))
    employment_type = models.CharField(max_length=20, choices=EmploymentType.choices, default=EmploymentType.FULL_TIME)
    employment_end_date = models.DateField(null=True, blank=True)
    termination_type = models.CharField(max_length=50, blank=True, help_text=_('Type of termination if applicable'))
    termination_date = models.DateField(null=True, blank=True)
    termination_reason = models.TextField(blank=True)
    
    # Position and Role
    position = models.CharField(max_length=255, blank=True)
    department = models.CharField(max_length=255, blank=True)
    designation = models.CharField(max_length=255, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    
    # Assignment Information
    is_form_teacher = models.BooleanField(default=False)
    form_teacher_classes = models.CharField(max_length=255, blank=True, help_text=_('Classes assigned as form teacher'))
    is_cca_instructor = models.BooleanField(default=False)
    cca_assignments = models.CharField(max_length=255, blank=True, help_text=_('CCA assignments'))
    
    # Review Officer (RO)
    review_officer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='staff_under_review',
        limit_choices_to={'role__in': ['admin', 'principal', 'staff']},
        help_text=_('Review Officer assigned')
    )
    
    # Performance
    performance_rating = models.CharField(max_length=50, blank=True)
    last_review_date = models.DateField(null=True, blank=True)
    next_review_date = models.DateField(null=True, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_staff',
        limit_choices_to={'role__in': ['admin', 'principal', 'staff']}
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['staff_id']),
            models.Index(fields=['status']),
            models.Index(fields=['employment_start_date']),
        ]
    
    def __str__(self):
        return f"{self.staff_id} - {self.get_full_name()}"
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
    
    @property
    def employment_duration_days(self):
        """Calculate employment duration in days."""
        if self.employment_end_date:
            return (self.employment_end_date - self.employment_start_date).days
        today = timezone.now().date()
        return (today - self.employment_start_date).days


class StaffAttendance(models.Model):
    """Staff attendance tracking."""
    
    class Status(models.TextChoices):
        PRESENT = 'present', _('Present')
        ABSENT = 'absent', _('Absent')
        LATE = 'late', _('Late')
        LEAVE = 'leave', _('On Leave')
        MC = 'mc', _('Medical Certificate')
        HALF_DAY = 'half_day', _('Half Day')
    
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PRESENT)
    check_in_time = models.TimeField(null=True, blank=True)
    check_out_time = models.TimeField(null=True, blank=True)
    remarks = models.TextField(blank=True)
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date', 'staff']
        unique_together = ['staff', 'date']
        indexes = [
            models.Index(fields=['staff', 'date']),
            models.Index(fields=['date', 'status']),
        ]
    
    def __str__(self):
        return f"{self.staff} - {self.date} - {self.status}"


class StaffPerformance(models.Model):
    """Staff performance tracking."""
    
    class Rating(models.TextChoices):
        EXCELLENT = 'excellent', _('Excellent')
        GOOD = 'good', _('Good')
        SATISFACTORY = 'satisfactory', _('Satisfactory')
        NEEDS_IMPROVEMENT = 'needs_improvement', _('Needs Improvement')
        UNSATISFACTORY = 'unsatisfactory', _('Unsatisfactory')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='performance_records')
    review_period_start = models.DateField()
    review_period_end = models.DateField()
    review_date = models.DateField()
    
    # Ratings
    overall_rating = models.CharField(max_length=30, choices=Rating.choices)
    teaching_rating = models.CharField(max_length=30, choices=Rating.choices, blank=True)
    classroom_management_rating = models.CharField(max_length=30, choices=Rating.choices, blank=True)
    collaboration_rating = models.CharField(max_length=30, choices=Rating.choices, blank=True)
    professionalism_rating = models.CharField(max_length=30, choices=Rating.choices, blank=True)
    
    # Evaluation
    strengths = models.TextField(blank=True)
    areas_for_improvement = models.TextField(blank=True)
    goals = models.JSONField(default=list, help_text=_('Goals for next review period'))
    comments = models.TextField(blank=True)
    
    # Reviewers
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='reviewed_performances',
        limit_choices_to={'role__in': ['admin', 'principal', 'staff']}
    )
    review_officer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='officer_reviewed_performances',
        limit_choices_to={'role__in': ['admin', 'principal', 'staff']}
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-review_date']
        indexes = [
            models.Index(fields=['staff', '-review_date']),
            models.Index(fields=['review_date']),
        ]
    
    def __str__(self):
        return f"{self.staff} - Performance Review {self.review_date}"


class StaffTraining(models.Model):
    """Staff training records."""
    
    class Status(models.TextChoices):
        PLANNED = 'planned', _('Planned')
        IN_PROGRESS = 'in_progress', _('In Progress')
        COMPLETED = 'completed', _('Completed')
        CANCELLED = 'cancelled', _('Cancelled')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='trainings')
    training_name = models.CharField(max_length=255)
    training_provider = models.CharField(max_length=255, blank=True)
    training_type = models.CharField(max_length=100, blank=True, help_text=_('e.g., Professional Development, Certification'))
    
    # Dates
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    completion_date = models.DateField(null=True, blank=True)
    
    # Details
    description = models.TextField(blank=True)
    duration_hours = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PLANNED)
    
    # Certification
    certificate_issued = models.BooleanField(default=False)
    certificate_number = models.CharField(max_length=100, blank=True)
    certificate_file = models.FileField(
        upload_to='staff_training_certificates/%Y/%m/%d/',
        null=True,
        blank=True
    )
    
    # Metadata
    registered_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='registered_trainings',
        limit_choices_to={'role__in': ['admin', 'principal', 'staff']}
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-start_date', '-created_at']
        indexes = [
            models.Index(fields=['staff', 'status']),
            models.Index(fields=['status', '-start_date']),
        ]
    
    def __str__(self):
        return f"{self.staff} - {self.training_name} - {self.status}"
