"""
Serializers for students app.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    Student, Document, ITPDocument, Attendance, LeaveRequest,
    StudentApplication, TransferRequest, BehaviorIncident,
    HomeBasedLearning, IEP, StudentCase, CaseNote, Caseload
)

User = get_user_model()


class StudentSerializer(serializers.ModelSerializer):
    """Serializer for Student model."""
    full_name = serializers.SerializerMethodField()
    age = serializers.SerializerMethodField()
    form_teacher_name = serializers.SerializerMethodField()
    parent_guardian_1_name = serializers.SerializerMethodField()
    parent_guardian_2_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Student
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    
    def get_age(self, obj):
        return obj.age
    
    def get_form_teacher_name(self, obj):
        if obj.form_teacher:
            return obj.form_teacher.get_full_name()
        return None
    
    def get_parent_guardian_1_name(self, obj):
        if obj.parent_guardian_1:
            return obj.parent_guardian_1.get_full_name()
        return None
    
    def get_parent_guardian_2_name(self, obj):
        if obj.parent_guardian_2:
            return obj.parent_guardian_2.get_full_name()
        return None


class StudentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating students."""
    
    class Meta:
        model = Student
        exclude = ('created_at', 'updated_at')
    
    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class StudentListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for student lists."""
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Student
        fields = ('id', 'student_id', 'first_name', 'last_name', 'full_name', 
                  'programme', 'level', 'status', 'admission_date')
    
    def get_full_name(self, obj):
        return obj.get_full_name()


class DocumentSerializer(serializers.ModelSerializer):
    """Serializer for Document model."""
    file_name = serializers.SerializerMethodField()
    file_url = serializers.SerializerMethodField()
    uploaded_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Document
        fields = '__all__'
        read_only_fields = ('id', 'file_size', 'created_at', 'updated_at')
    
    def get_file_name(self, obj):
        if obj.file:
            return obj.file.name.split('/')[-1]
        return None
    
    def get_file_url(self, obj):
        if obj.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.file.url)
        return None
    
    def get_uploaded_by_name(self, obj):
        if obj.uploaded_by:
            return obj.uploaded_by.get_full_name()
        return None


class DocumentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating documents."""
    
    class Meta:
        model = Document
        exclude = ('uploaded_by', 'created_at', 'updated_at')
    
    def create(self, validated_data):
        validated_data['uploaded_by'] = self.context['request'].user
        return super().create(validated_data)


class AttendanceSerializer(serializers.ModelSerializer):
    """Serializer for Attendance model."""
    student_name = serializers.SerializerMethodField()
    recorded_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Attendance
        fields = '__all__'
        read_only_fields = ('created_at',)
    
    def get_student_name(self, obj):
        return obj.student.get_full_name()
    
    def get_recorded_by_name(self, obj):
        if obj.recorded_by:
            return obj.recorded_by.get_full_name()
        return None


class LeaveRequestSerializer(serializers.ModelSerializer):
    """Serializer for LeaveRequest model."""
    student_name = serializers.SerializerMethodField()
    duration_days = serializers.SerializerMethodField()
    submitted_by_name = serializers.SerializerMethodField()
    approved_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = LeaveRequest
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'approved_by', 'approval_date')
    
    def get_student_name(self, obj):
        return obj.student.get_full_name()
    
    def get_duration_days(self, obj):
        return obj.duration_days
    
    def get_submitted_by_name(self, obj):
        if obj.submitted_by:
            return obj.submitted_by.get_full_name()
        return None
    
    def get_approved_by_name(self, obj):
        if obj.approved_by:
            return obj.approved_by.get_full_name()
        return None


class StudentApplicationSerializer(serializers.ModelSerializer):
    """Serializer for StudentApplication model."""
    full_name = serializers.SerializerMethodField()
    processed_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = StudentApplication
        fields = '__all__'
        read_only_fields = ('id', 'application_number', 'application_date', 'created_at', 'updated_at')
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    
    def get_processed_by_name(self, obj):
        if obj.processed_by:
            return obj.processed_by.get_full_name()
        return None


class TransferRequestSerializer(serializers.ModelSerializer):
    """Serializer for TransferRequest model."""
    student_name = serializers.SerializerMethodField()
    submitted_by_name = serializers.SerializerMethodField()
    approved_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = TransferRequest
        fields = '__all__'
        read_only_fields = ('id', 'requested_date', 'created_at', 'updated_at')
    
    def get_student_name(self, obj):
        return obj.student.get_full_name()
    
    def get_submitted_by_name(self, obj):
        if obj.submitted_by:
            return obj.submitted_by.get_full_name()
        return None
    
    def get_approved_by_name(self, obj):
        if obj.approved_by:
            return obj.approved_by.get_full_name()
        return None


# Phase 3: Student Development & Case Management Serializers


class BehaviorIncidentSerializer(serializers.ModelSerializer):
    """Serializer for BehaviorIncident model."""
    student_name = serializers.SerializerMethodField()
    recorded_by_name = serializers.SerializerMethodField()
    reviewed_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = BehaviorIncident
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'reviewed_by', 'review_date')
    
    def get_student_name(self, obj):
        return obj.student.get_full_name()
    
    def get_recorded_by_name(self, obj):
        if obj.recorded_by:
            return obj.recorded_by.get_full_name()
        return None
    
    def get_reviewed_by_name(self, obj):
        if obj.reviewed_by:
            return obj.reviewed_by.get_full_name()
        return None


class HomeBasedLearningSerializer(serializers.ModelSerializer):
    """Serializer for HomeBasedLearning model."""
    student_name = serializers.SerializerMethodField()
    duration_days = serializers.SerializerMethodField()
    assigned_by_name = serializers.SerializerMethodField()
    monitored_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = HomeBasedLearning
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def get_student_name(self, obj):
        return obj.student.get_full_name()
    
    def get_duration_days(self, obj):
        return obj.duration_days
    
    def get_assigned_by_name(self, obj):
        if obj.assigned_by:
            return obj.assigned_by.get_full_name()
        return None
    
    def get_monitored_by_name(self, obj):
        if obj.monitored_by:
            return obj.monitored_by.get_full_name()
        return None


class IEPSerializer(serializers.ModelSerializer):
    """Serializer for IEP model."""
    student_name = serializers.SerializerMethodField()
    created_by_name = serializers.SerializerMethodField()
    coordinator_name = serializers.SerializerMethodField()
    team_members_names = serializers.SerializerMethodField()
    
    class Meta:
        model = IEP
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def get_student_name(self, obj):
        return obj.student.get_full_name()
    
    def get_created_by_name(self, obj):
        if obj.created_by:
            return obj.created_by.get_full_name()
        return None
    
    def get_coordinator_name(self, obj):
        if obj.coordinator:
            return obj.coordinator.get_full_name()
        return None
    
    def get_team_members_names(self, obj):
        return [member.get_full_name() for member in obj.team_members.all()]


class StudentCaseSerializer(serializers.ModelSerializer):
    """Serializer for StudentCase model."""
    student_name = serializers.SerializerMethodField()
    referred_by_name = serializers.SerializerMethodField()
    triaged_by_name = serializers.SerializerMethodField()
    assigned_to_name = serializers.SerializerMethodField()
    case_team_names = serializers.SerializerMethodField()
    
    class Meta:
        model = StudentCase
        fields = '__all__'
        read_only_fields = ('id', 'case_number', 'opened_date', 'created_at', 'updated_at', 'triaged_by', 'triage_date', 'assignment_date')
    
    def get_student_name(self, obj):
        return obj.student.get_full_name()
    
    def get_referred_by_name(self, obj):
        if obj.referred_by:
            return obj.referred_by.get_full_name()
        return None
    
    def get_triaged_by_name(self, obj):
        if obj.triaged_by:
            return obj.triaged_by.get_full_name()
        return None
    
    def get_assigned_to_name(self, obj):
        if obj.assigned_to:
            return obj.assigned_to.get_full_name()
        return None
    
    def get_case_team_names(self, obj):
        return [member.get_full_name() for member in obj.case_team.all()]


class CaseNoteSerializer(serializers.ModelSerializer):
    """Serializer for CaseNote model."""
    case_number = serializers.SerializerMethodField()
    created_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = CaseNote
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')
    
    def get_case_number(self, obj):
        return obj.case.case_number
    
    def get_created_by_name(self, obj):
        if obj.created_by:
            return obj.created_by.get_full_name()
        return None


class CaseloadSerializer(serializers.ModelSerializer):
    """Serializer for Caseload model."""
    coordinator_name = serializers.SerializerMethodField()
    student_count = serializers.SerializerMethodField()
    case_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Caseload
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def get_coordinator_name(self, obj):
        return obj.coordinator.get_full_name()
    
    def get_student_count(self, obj):
        return obj.students.count()
    
    def get_case_count(self, obj):
        return obj.cases.count()

