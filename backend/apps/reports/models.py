"""
Report generation models.
"""
from django.db import models
from django.core.validators import FileExtensionValidator
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from apps.core.models import User
from apps.students.models import Student
import uuid


class Report(models.Model):
    """Base model for generated reports."""
    
    class ReportType(models.TextChoices):
        STUDENT_ACHIEVEMENT = 'student_achievement', _('Student Achievement Report')
        SIGNIFICANT_OBSERVATION = 'significant_observation', _('Significant Observation Report')
        ATTENDANCE_ABSENTEEISM = 'attendance_absenteeism', _('Attendance/Absenteeism Report')
        FAS_CASES = 'fas_cases', _('FAS Cases Report')
        ALUMNI = 'alumni', _('Alumni Report')
        APPLICATION_STATUS = 'application_status', _('Application Status Report')
        VACANCY = 'vacancy', _('Vacancy Report')
        ENROLLMENT = 'enrollment', _('Enrollment Report')
        STAFF_EMPLOYMENT = 'staff_employment', _('Staff Employment Report')
        STAFF_TRAINING = 'staff_training', _('Staff Training Report')
    
    class Format(models.TextChoices):
        PDF = 'pdf', _('PDF')
        EXCEL = 'excel', _('Excel')
    
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        GENERATING = 'generating', _('Generating')
        COMPLETED = 'completed', _('Completed')
        FAILED = 'failed', _('Failed')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    report_type = models.CharField(max_length=50, choices=ReportType.choices)
    format = models.CharField(max_length=10, choices=Format.choices, default=Format.PDF)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    
    # Report parameters
    parameters = models.JSONField(default=dict, help_text=_('Report generation parameters'))
    
    # Generated file
    file = models.FileField(
        upload_to='reports/%Y/%m/%d/',
        null=True,
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'xlsx', 'xls'])]
    )
    file_size = models.PositiveIntegerField(null=True, blank=True)
    
    # Metadata
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    generated_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True, help_text=_('Report expiry date'))
    
    # Access Control
    visible_to = models.ManyToManyField(
        User,
        blank=True,
        related_name='visible_reports',
        help_text=_('Users with access to view this report')
    )
    
    # Notes
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['report_type', 'status']),
            models.Index(fields=['generated_by', '-created_at']),
            models.Index(fields=['status', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.get_report_type_display()} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"


class ReportTemplate(models.Model):
    """Template for report generation."""
    
    class ReportType(models.TextChoices):
        STUDENT_ACHIEVEMENT = 'student_achievement', _('Student Achievement Report')
        SIGNIFICANT_OBSERVATION = 'significant_observation', _('Significant Observation Report')
        ATTENDANCE_ABSENTEEISM = 'attendance_absenteeism', _('Attendance/Absenteeism Report')
        FAS_CASES = 'fas_cases', _('FAS Cases Report')
        ALUMNI = 'alumni', _('Alumni Report')
        APPLICATION_STATUS = 'application_status', _('Application Status Report')
        VACANCY = 'vacancy', _('Vacancy Report')
        ENROLLMENT = 'enrollment', _('Enrollment Report')
        STAFF_EMPLOYMENT = 'staff_employment', _('Staff Employment Report')
        STAFF_TRAINING = 'staff_training', _('Staff Training Report')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    report_type = models.CharField(max_length=50, choices=ReportType.choices)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    
    # Template configuration
    template_config = models.JSONField(default=dict, help_text=_('Template configuration'))
    
    # Access Control
    is_default = models.BooleanField(default=False, help_text=_('Default template for this report type'))
    visible_to = models.ManyToManyField(
        User,
        blank=True,
        related_name='visible_templates',
        help_text=_('Users with access to use this template')
    )
    
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = [['report_type', 'is_default']]
    
    def __str__(self):
        return f"{self.name} - {self.get_report_type_display()}"
