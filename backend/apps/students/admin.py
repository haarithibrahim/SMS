"""
Django admin configuration for students app.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Student, Document, ITPDocument, Attendance, LeaveRequest,
    StudentApplication, TransferRequest
)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    """Admin for Student model."""
    list_display = ('student_id', 'get_full_name', 'programme', 'level', 'status', 'form_teacher', 'created_at')
    list_filter = ('status', 'programme', 'level', 'gender', 'created_at')
    search_fields = ('student_id', 'first_name', 'last_name', 'email', 'phone')
    readonly_fields = ('id', 'created_at', 'updated_at', 'age')
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'student_id', 'first_name', 'last_name', 'date_of_birth', 'age', 'gender', 'nationality', 'race')
        }),
        ('Contact Information', {
            'fields': ('address', 'postal_code', 'phone', 'email')
        }),
        ('Academic Information', {
            'fields': ('admission_date', 'programme', 'level', 'form_teacher', 'status')
        }),
        ('Medical Information', {
            'fields': ('medical_conditions', 'allergies', 'medications', 
                      'emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relation')
        }),
        ('Parent/Guardian Information', {
            'fields': ('parent_guardian_1', 'parent_guardian_2')
        }),
        ('Metadata', {
            'fields': ('created_by', 'created_at', 'updated_at')
        }),
    )
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    get_full_name.short_description = 'Name'
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('form_teacher', 'parent_guardian_1', 'parent_guardian_2', 'created_by')


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    """Admin for Document model."""
    list_display = ('title', 'student', 'document_type', 'file_size_display', 'uploaded_by', 'is_private', 'created_at')
    list_filter = ('document_type', 'is_private', 'created_at')
    search_fields = ('title', 'description', 'student__student_id', 'student__first_name', 'student__last_name')
    readonly_fields = ('id', 'file_size', 'created_at', 'updated_at', 'file_link')
    fieldsets = (
        ('Document Information', {
            'fields': ('id', 'student', 'document_type', 'title', 'description', 'file', 'file_size', 'file_link')
        }),
        ('Access Control', {
            'fields': ('uploaded_by', 'is_private')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def file_size_display(self, obj):
        if obj.file_size:
            size_kb = obj.file_size / 1024
            if size_kb < 1024:
                return f"{size_kb:.2f} KB"
            else:
                size_mb = size_kb / 1024
                return f"{size_mb:.2f} MB"
        return "-"
    file_size_display.short_description = 'File Size'
    
    def file_link(self, obj):
        if obj.file:
            return format_html('<a href="{}" target="_blank">Download</a>', obj.file.url)
        return "-"
    file_link.short_description = 'File Link'


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    """Admin for Attendance model."""
    list_display = ('student', 'date', 'status', 'recorded_by', 'created_at')
    list_filter = ('status', 'date', 'created_at')
    search_fields = ('student__student_id', 'student__first_name', 'student__last_name', 'remarks')
    readonly_fields = ('created_at',)
    date_hierarchy = 'date'
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('student', 'recorded_by')


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    """Admin for LeaveRequest model."""
    list_display = ('student', 'leave_type', 'start_date', 'end_date', 'duration_days_display', 'status', 'submitted_by', 'approved_by', 'created_at')
    list_filter = ('status', 'leave_type', 'start_date', 'created_at')
    search_fields = ('student__student_id', 'student__first_name', 'student__last_name', 'reason')
    readonly_fields = ('id', 'created_at', 'updated_at', 'duration_days_display')
    date_hierarchy = 'start_date'
    
    fieldsets = (
        ('Leave Information', {
            'fields': ('id', 'student', 'leave_type', 'start_date', 'end_date', 'duration_days_display', 'reason', 'status')
        }),
        ('Medical Certificate', {
            'fields': ('medical_certificate',)
        }),
        ('Approval', {
            'fields': ('submitted_by', 'approved_by', 'approval_date', 'approval_notes')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def duration_days_display(self, obj):
        return f"{obj.duration_days} days"
    duration_days_display.short_description = 'Duration'


@admin.register(StudentApplication)
class StudentApplicationAdmin(admin.ModelAdmin):
    """Admin for StudentApplication model."""
    list_display = ('application_number', 'get_full_name', 'programme_applied', 'level_applied', 'status', 'application_date', 'processed_by')
    list_filter = ('status', 'programme_applied', 'level_applied', 'application_date')
    search_fields = ('application_number', 'first_name', 'last_name', 'parent_guardian_email', 'parent_guardian_phone')
    readonly_fields = ('id', 'application_number', 'application_date', 'created_at', 'updated_at')
    date_hierarchy = 'application_date'
    
    fieldsets = (
        ('Application Information', {
            'fields': ('id', 'application_number', 'status', 'application_date')
        }),
        ('Applicant Information', {
            'fields': ('first_name', 'last_name', 'date_of_birth', 'gender', 'nationality')
        }),
        ('Contact Information', {
            'fields': ('parent_guardian_name', 'parent_guardian_email', 'parent_guardian_phone', 'address')
        }),
        ('Application Details', {
            'fields': ('programme_applied', 'level_applied', 'previous_school', 'special_needs', 'additional_notes')
        }),
        ('Processing', {
            'fields': ('processed_by', 'processed_date', 'decision_notes', 'student')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    get_full_name.short_description = 'Name'


@admin.register(TransferRequest)
class TransferRequestAdmin(admin.ModelAdmin):
    """Admin for TransferRequest model."""
    list_display = ('student', 'transfer_type', 'status', 'requested_date', 'effective_date', 'submitted_by', 'approved_by', 'created_at')
    list_filter = ('status', 'transfer_type', 'requested_date', 'created_at')
    search_fields = ('student__student_id', 'student__first_name', 'student__last_name', 'destination_school', 'reason')
    readonly_fields = ('id', 'requested_date', 'created_at', 'updated_at')
    date_hierarchy = 'requested_date'
    
    fieldsets = (
        ('Transfer Information', {
            'fields': ('id', 'student', 'transfer_type', 'status', 'requested_date', 'effective_date', 'reason')
        }),
        ('Transfer Details', {
            'fields': ('destination_school', 'destination_programme', 'destination_level')
        }),
        ('Progress Tracking', {
            'fields': ('current_step', 'progress_notes')
        }),
        ('Approval', {
            'fields': ('submitted_by', 'approved_by', 'approval_date', 'approval_notes')
        }),
        ('Documents', {
            'fields': ('transfer_documents',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at')
        }),
    )


admin.site.register(ITPDocument)
