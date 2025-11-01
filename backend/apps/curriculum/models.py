"""
Curriculum planning and deployment models.
"""
from django.db import models
from django.core.validators import FileExtensionValidator
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from apps.core.models import User
from apps.students.models import Student
from apps.staff.models import Staff
import uuid


class ResourceFolder(models.Model):
    """Folder structure for curriculum resources."""
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        help_text=_('Parent folder')
    )
    learning_domain = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('e.g., S&S, SOW, Lesson Plans, Worksheets')
    )
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['parent', 'name']),
            models.Index(fields=['learning_domain']),
        ]
    
    def __str__(self):
        return self.name


class CurriculumResource(models.Model):
    """Curriculum resources and documents."""
    
    class ResourceType(models.TextChoices):
        S_S = 's_s', _('S&S Document')
        SOW = 'sow', _('SOW (Scheme of Work)')
        LESSON_PLAN = 'lesson_plan', _('Lesson Plan')
        WORKSHEET = 'worksheet', _('Worksheet')
        ASSESSMENT = 'assessment', _('Assessment')
        PRESENTATION = 'presentation', _('Presentation')
        REFERENCE = 'reference', _('Reference Material')
        OTHER = 'other', _('Other')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    resource_type = models.CharField(max_length=30, choices=ResourceType.choices)
    folder = models.ForeignKey(
        ResourceFolder,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='resources'
    )
    
    # File
    file = models.FileField(
        upload_to='curriculum_resources/%Y/%m/%d/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'xlsx', 'xls', 'pptx', 'ppt', 'jpg', 'jpeg', 'png'])]
    )
    file_size = models.PositiveIntegerField(null=True, blank=True)
    
    # Subject and Level
    subject = models.CharField(max_length=100, blank=True)
    level = models.CharField(max_length=50, blank=True)
    programme = models.CharField(max_length=100, blank=True)
    
    # Metadata
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Access Control
    is_public = models.BooleanField(default=True, help_text=_('Public resources visible to all staff'))
    visible_to = models.ManyToManyField(
        User,
        blank=True,
        related_name='visible_resources',
        help_text=_('Users with access to view this resource')
    )
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['resource_type', 'subject']),
            models.Index(fields=['folder', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.get_resource_type_display()}"
    
    def save(self, *args, **kwargs):
        if self.file:
            self.file_size = self.file.size
        super().save(*args, **kwargs)


class InventoryItem(models.Model):
    """Resource inventory tracking."""
    
    class Status(models.TextChoices):
        AVAILABLE = 'available', _('Available')
        IN_USE = 'in_use', _('In Use')
        RESERVED = 'reserved', _('Reserved')
        MAINTENANCE = 'maintenance', _('Under Maintenance')
        DAMAGED = 'damaged', _('Damaged')
        RETIRED = 'retired', _('Retired')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    item_code = models.CharField(max_length=50, unique=True, help_text=_('Unique item code'))
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100, blank=True, help_text=_('Item category'))
    
    # Quantity
    quantity_total = models.PositiveIntegerField(default=1)
    quantity_available = models.PositiveIntegerField(default=1)
    quantity_in_use = models.PositiveIntegerField(default=0)
    
    # Location
    location = models.CharField(max_length=255, blank=True)
    storage_location = models.CharField(max_length=255, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE)
    
    # Metadata
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['item_code']
        indexes = [
            models.Index(fields=['item_code']),
            models.Index(fields=['category', 'status']),
        ]
    
    def __str__(self):
        return f"{self.item_code} - {self.name}"


class InventoryTransaction(models.Model):
    """Inventory transaction tracking."""
    
    class TransactionType(models.TextChoices):
        CHECKOUT = 'checkout', _('Checkout')
        RETURN = 'return', _('Return')
        ADD = 'add', _('Add to Inventory')
        REMOVE = 'remove', _('Remove from Inventory')
        TRANSFER = 'transfer', _('Transfer')
        MAINTENANCE = 'maintenance', _('Maintenance')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    item = models.ForeignKey(InventoryItem, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=20, choices=TransactionType.choices)
    quantity = models.PositiveIntegerField(default=1)
    date = models.DateField()
    
    # Details
    staff = models.ForeignKey(
        Staff,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='inventory_transactions'
    )
    notes = models.TextField(blank=True)
    
    # Processing
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date', '-created_at']
        indexes = [
            models.Index(fields=['item', '-date']),
            models.Index(fields=['staff', '-date']),
        ]
    
    def __str__(self):
        return f"{self.item} - {self.get_transaction_type_display()} - {self.date}"


class LessonObservation(models.Model):
    """Lesson observation form with feedback workflow."""
    
    class Status(models.TextChoices):
        SCHEDULED = 'scheduled', _('Scheduled')
        OBSERVED = 'observed', _('Observed')
        FEEDBACK_PENDING = 'feedback_pending', _('Feedback Pending')
        COMPLETED = 'completed', _('Completed')
        CANCELLED = 'cancelled', _('Cancelled')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    teacher = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='lesson_observations')
    observer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='observed_lessons',
        limit_choices_to={'role__in': ['admin', 'principal', 'staff', 'teacher']}
    )
    
    # Lesson Details
    subject = models.CharField(max_length=100)
    level = models.CharField(max_length=50)
    lesson_topic = models.CharField(max_length=255)
    scheduled_date = models.DateField()
    scheduled_time = models.TimeField()
    actual_date = models.DateField(null=True, blank=True)
    actual_time = models.TimeField(null=True, blank=True)
    
    # Observation Form
    observation_form = models.JSONField(default=dict, help_text=_('Observation form data'))
    strengths = models.TextField(blank=True)
    areas_for_improvement = models.TextField(blank=True)
    recommendations = models.TextField(blank=True)
    overall_rating = models.CharField(max_length=50, blank=True)
    
    # Feedback
    feedback_provided = models.BooleanField(default=False)
    feedback_date = models.DateTimeField(null=True, blank=True)
    teacher_comments = models.TextField(blank=True)
    follow_up_required = models.BooleanField(default=False)
    follow_up_date = models.DateField(null=True, blank=True)
    
    # Status
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.SCHEDULED)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-scheduled_date']
        indexes = [
            models.Index(fields=['teacher', 'status']),
            models.Index(fields=['observer', '-scheduled_date']),
        ]
    
    def __str__(self):
        return f"{self.teacher} - {self.subject} - {self.scheduled_date}"


class AssessmentTemplate(models.Model):
    """Customizable assessment templates."""
    
    class AssessmentType(models.TextChoices):
        NUMERACY = 'numeracy', _('Numeracy Results Analysis')
        LITERACY = 'literacy', _('Literacy Assessment')
        SKILLS = 'skills', _('Skills Assessment')
        BEHAVIOR = 'behavior', _('Behavior Assessment')
        OTHER = 'other', _('Other')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    assessment_type = models.CharField(max_length=30, choices=AssessmentType.choices)
    
    # Template Configuration
    template_config = models.JSONField(default=dict, help_text=_('Template configuration and fields'))
    
    # Subject and Level
    subject = models.CharField(max_length=100, blank=True)
    level = models.CharField(max_length=50, blank=True)
    programme = models.CharField(max_length=100, blank=True)
    
    # Access Control
    is_default = models.BooleanField(default=False)
    visible_to = models.ManyToManyField(
        User,
        blank=True,
        related_name='visible_assessment_templates'
    )
    
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['assessment_type', 'subject']),
        ]
    
    def __str__(self):
        return f"{self.name} - {self.get_assessment_type_display()}"


class FormTeacherAssignment(models.Model):
    """Form teacher assignment."""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='form_teacher_assignments')
    form_teacher = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='form_teacher_students')
    class_name = models.CharField(max_length=100, help_text=_('Class name/identifier'))
    academic_year = models.CharField(max_length=20, help_text=_('Academic year'))
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['academic_year', 'class_name']
        unique_together = [['student', 'academic_year', 'is_active']]
        indexes = [
            models.Index(fields=['form_teacher', 'is_active']),
            models.Index(fields=['academic_year', 'class_name']),
        ]
    
    def __str__(self):
        return f"{self.student} - {self.class_name} - {self.form_teacher}"


class CCAAssignment(models.Model):
    """CCA (Co-Curricular Activity) assignment."""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='cca_assignments')
    cca_name = models.CharField(max_length=255)
    instructor = models.ForeignKey(
        Staff,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cca_students'
    )
    academic_year = models.CharField(max_length=20)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['academic_year', 'cca_name']
        indexes = [
            models.Index(fields=['student', 'is_active']),
            models.Index(fields=['instructor', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.student} - {self.cca_name} - {self.academic_year}"
