"""
Admin module models (FAS, Volunteers, Requisition, HR).
"""
from django.db import models
from django.core.validators import FileExtensionValidator
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from apps.core.models import User
from apps.students.models import Student, Document
from apps.staff.models import Staff
import uuid


# Phase 8: Admin Module - FAS & Volunteer


class FASApplication(models.Model):
    """Financial Assistance Scheme (FAS) application."""
    
    class Status(models.TextChoices):
        DRAFT = 'draft', _('Draft')
        SUBMITTED = 'submitted', _('Submitted')
        UNDER_REVIEW = 'under_review', _('Under Review')
        APPROVED = 'approved', _('Approved')
        REJECTED = 'rejected', _('Rejected')
        CANCELLED = 'cancelled', _('Cancelled')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='fas_applications')
    application_number = models.CharField(max_length=50, unique=True)
    
    # Application Details
    family_income = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    household_size = models.PositiveIntegerField(null=True, blank=True)
    reasons = models.TextField(help_text=_('Reasons for financial assistance'))
    supporting_documents = models.ManyToManyField(
        'Document',
        blank=True,
        related_name='fas_applications',
        help_text=_('Supporting documents')
    )
    
    # Status
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.DRAFT)
    submission_date = models.DateTimeField(null=True, blank=True)
    
    # Approval Workflow
    submitted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='submitted_fas_applications',
        limit_choices_to={'role': 'social_worker'}
    )
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_fas_applications',
        limit_choices_to={'role': 'principal'}
    )
    approval_date = models.DateTimeField(null=True, blank=True)
    approval_notes = models.TextField(blank=True)
    
    # Amount
    approved_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    disbursement_date = models.DateField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-submission_date', '-created_at']
        indexes = [
            models.Index(fields=['application_number']),
            models.Index(fields=['student', 'status']),
            models.Index(fields=['status', '-submission_date']),
        ]
    
    def __str__(self):
        return f"{self.application_number} - {self.student} - {self.status}"


class Volunteer(models.Model):
    """Volunteer management."""
    
    class Status(models.TextChoices):
        ACTIVE = 'active', _('Active')
        INACTIVE = 'inactive', _('Inactive')
        SUSPENDED = 'suspended', _('Suspended')
    
    # Basic Information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    volunteer_id = models.CharField(max_length=50, unique=True, help_text=_('Unique volunteer identifier'))
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=Staff.Gender.choices, blank=True)
    nationality = models.CharField(max_length=100, blank=True)
    
    # Contact Information
    address = models.TextField(blank=True)
    postal_code = models.CharField(max_length=10, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    emergency_contact_name = models.CharField(max_length=150, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    
    # Volunteer Details
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    area_of_interest = models.CharField(max_length=255, blank=True)
    skills = models.TextField(blank=True)
    
    # Volunteer Hours
    total_hours = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['volunteer_id']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"{self.volunteer_id} - {self.get_full_name()}"
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()


class VolunteerHours(models.Model):
    """Volunteer hours tracking."""
    volunteer = models.ForeignKey(Volunteer, on_delete=models.CASCADE, related_name='volunteer_hours')
    date = models.DateField()
    hours = models.DecimalField(max_digits=5, decimal_places=2)
    activity = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date']
        indexes = [
            models.Index(fields=['volunteer', '-date']),
            models.Index(fields=['date']),
        ]
    
    def __str__(self):
        return f"{self.volunteer} - {self.date} - {self.hours} hours"


# Phase 9: Requisition Approval System


class Invoice(models.Model):
    """Invoice submission and approval."""
    
    class Status(models.TextChoices):
        DRAFT = 'draft', _('Draft')
        SUBMITTED = 'submitted', _('Submitted')
        VERIFIED = 'verified', _('Verified')
        APPROVED = 'approved', _('Approved')
        REJECTED = 'rejected', _('Rejected')
        PROCESSING = 'processing', _('Processing Payment')
        PAID = 'paid', _('Paid')
        CANCELLED = 'cancelled', _('Cancelled')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice_number = models.CharField(max_length=100, unique=True)
    invoice_date = models.DateField()
    due_date = models.DateField(null=True, blank=True)
    
    # Invoice Details
    vendor_name = models.CharField(max_length=255)
    vendor_address = models.TextField(blank=True)
    description = models.TextField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default='SGD')
    
    # Budget
    budget_code = models.CharField(max_length=100, blank=True)
    budget_owner = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='invoices_as_budget_owner',
        limit_choices_to={'role__in': ['admin', 'principal', 'staff']}
    )
    
    # Files
    invoice_file = models.FileField(
        upload_to='invoices/%Y/%m/%d/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'jpg', 'jpeg', 'png'])]
    )
    
    # Status
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    
    # Submission
    submitted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='submitted_invoices',
        limit_choices_to={'role__in': ['admin', 'principal', 'staff']}
    )
    submission_date = models.DateTimeField(null=True, blank=True)
    
    # Verification
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_invoices',
        limit_choices_to={'role__in': ['admin', 'principal', 'staff']}
    )
    verification_date = models.DateTimeField(null=True, blank=True)
    verification_notes = models.TextField(blank=True)
    
    # Approval
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_invoices',
        limit_choices_to={'role__in': ['admin', 'principal']}
    )
    approval_date = models.DateTimeField(null=True, blank=True)
    approval_notes = models.TextField(blank=True)
    
    # Payment
    payment_voucher = models.ForeignKey(
        'PaymentVoucher',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='invoices'
    )
    payment_date = models.DateField(null=True, blank=True)
    payment_status = models.CharField(max_length=20, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-invoice_date', '-created_at']
        indexes = [
            models.Index(fields=['invoice_number']),
            models.Index(fields=['status', '-invoice_date']),
            models.Index(fields=['budget_owner', 'status']),
        ]
    
    def __str__(self):
        return f"{self.invoice_number} - {self.vendor_name} - {self.amount}"


class PaymentVoucher(models.Model):
    """Payment voucher for approved invoices."""
    
    class Status(models.TextChoices):
        DRAFT = 'draft', _('Draft')
        SUBMITTED = 'submitted', _('Submitted')
        APPROVED = 'approved', _('Approved')
        REJECTED = 'rejected', _('Rejected')
        PROCESSED = 'processed', _('Processed')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    voucher_number = models.CharField(max_length=100, unique=True)
    voucher_date = models.DateField()
    
    # Linked Invoice
    invoice = models.OneToOneField(
        Invoice,
        on_delete=models.CASCADE,
        related_name='voucher',
        null=True,
        blank=True
    )
    
    # Amount
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default='SGD')
    
    # File
    voucher_file = models.FileField(
        upload_to='payment_vouchers/%Y/%m/%d/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'xlsx', 'xls'])]
    )
    
    # Status
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    
    # Submission
    submitted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='submitted_vouchers',
        limit_choices_to={'role': 'finance'}
    )
    submission_date = models.DateTimeField(null=True, blank=True)
    
    # Approval
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_vouchers',
        limit_choices_to={'role__in': ['admin', 'principal']}
    )
    approval_date = models.DateTimeField(null=True, blank=True)
    approval_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-voucher_date', '-created_at']
        indexes = [
            models.Index(fields=['voucher_number']),
            models.Index(fields=['status', '-voucher_date']),
        ]
    
    def __str__(self):
        return f"{self.voucher_number} - {self.amount}"


# Phase 10: HR Recruitment System


class JobApplication(models.Model):
    """Employment application tracking."""
    
    class Status(models.TextChoices):
        SUBMITTED = 'submitted', _('Submitted')
        SCREENING = 'screening', _('Under Screening')
        INTERVIEW_SCHEDULED = 'interview_scheduled', _('Interview Scheduled')
        INTERVIEW_COMPLETED = 'interview_completed', _('Interview Completed')
        JOB_TRIAL = 'job_trial', _('Job Trial')
        MOE_CHECK = 'moe_check', _('MOE First-Level Check')
        SMC_APPROVAL = 'smc_approval', _('SMC Hiring Approval')
        OFFERED = 'offered', _('Offer Made')
        ACCEPTED = 'accepted', _('Accepted')
        REJECTED = 'rejected', _('Rejected')
        WITHDRAWN = 'withdrawn', _('Withdrawn')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application_number = models.CharField(max_length=50, unique=True)
    
    # Applicant Information
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=Staff.Gender.choices, blank=True)
    nationality = models.CharField(max_length=100, blank=True)
    
    # Contact Information
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.TextField(blank=True)
    
    # Position Applied
    position_applied = models.CharField(max_length=255)
    position_type = models.CharField(max_length=50, blank=True, help_text=_('e.g., Teacher, TA, Staff'))
    department = models.CharField(max_length=255, blank=True)
    
    # Application Details
    application_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.SUBMITTED)
    
    # Documents
    resume_file = models.FileField(
        upload_to='job_applications/%Y/%m/%d/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx'])]
    )
    cover_letter_file = models.FileField(
        upload_to='job_applications/%Y/%m/%d/',
        null=True,
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx'])]
    )
    
    # Qualifications
    qualifications = models.TextField(blank=True)
    experience = models.TextField(blank=True)
    additional_notes = models.TextField(blank=True)
    
    # Interview
    interview_invited = models.BooleanField(default=False)
    interview_invitation_date = models.DateTimeField(null=True, blank=True)
    interview_accepted = models.BooleanField(default=False)
    interview_scheduled_date = models.DateTimeField(null=True, blank=True)
    interview_completed = models.BooleanField(default=False)
    interview_completed_date = models.DateTimeField(null=True, blank=True)
    interview_notes = models.TextField(blank=True)
    
    # Job Trial (for teachers/TA)
    job_trial_required = models.BooleanField(default=False)
    job_trial_date = models.DateField(null=True, blank=True)
    job_trial_details = models.TextField(blank=True)
    job_trial_completed = models.BooleanField(default=False)
    job_trial_feedback = models.TextField(blank=True)
    
    # MOE First-Level Check (for teachers/TA)
    moe_check_required = models.BooleanField(default=False)
    moe_check_submitted = models.BooleanField(default=False)
    moe_check_submission_date = models.DateTimeField(null=True, blank=True)
    moe_check_approved = models.BooleanField(default=False)
    moe_check_approval_date = models.DateTimeField(null=True, blank=True)
    moe_check_notes = models.TextField(blank=True)
    
    # SMC Hiring Approval
    smc_approval_required = models.BooleanField(default=False)
    smc_approval_submitted = models.BooleanField(default=False)
    smc_approval_submission_date = models.DateTimeField(null=True, blank=True)
    smc_approval_approved = models.BooleanField(default=False)
    smc_approval_date = models.DateTimeField(null=True, blank=True)
    smc_approval_notes = models.TextField(blank=True)
    
    # Processing
    processed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='processed_applications',
        limit_choices_to={'role__in': ['admin', 'principal', 'staff']}
    )
    decision_notes = models.TextField(blank=True)
    
    # If hired, link to staff record
    staff = models.ForeignKey(
        Staff,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='job_application'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-application_date']
        indexes = [
            models.Index(fields=['application_number']),
            models.Index(fields=['status', '-application_date']),
            models.Index(fields=['position_applied']),
        ]
    
    def __str__(self):
        return f"{self.application_number} - {self.get_full_name()} - {self.position_applied}"
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
