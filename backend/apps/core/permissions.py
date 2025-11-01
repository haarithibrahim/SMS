"""
Custom permissions for role-based access control.
"""
from rest_framework import permissions


class IsAdminOrReadOnly(permissions.BasePermission):
    """Allow admin to edit, others read-only."""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user.is_authenticated
        return request.user.is_authenticated and request.user.role == 'admin'


class IsAdminOrPrincipal(permissions.BasePermission):
    """Allow admin or principal to access."""
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.role in ['admin', 'principal']


class IsStaffOrAbove(permissions.BasePermission):
    """Allow staff, teachers, and above to access."""
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        staff_roles = ['admin', 'principal', 'staff', 'teacher']
        return request.user.role in staff_roles


class IsSocialWorkerOrAbove(permissions.BasePermission):
    """Allow social worker and above to access."""
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.role in ['admin', 'principal', 'social_worker', 'caseload_coordinator']


class IsFinanceOrAbove(permissions.BasePermission):
    """Allow finance and above to access."""
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.role in ['admin', 'principal', 'finance']


class IsOwnerOrStaff(permissions.BasePermission):
    """Allow owner or staff to access."""
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        # Check if user owns the object
        if hasattr(obj, 'user'):
            return obj.user == request.user
        if hasattr(obj, 'created_by'):
            return obj.created_by == request.user
        return False


