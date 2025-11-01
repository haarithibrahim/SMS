"""
Utility functions for core app.
"""
from auditlog.models import LogEntry
from .models import AuditLog, User


def create_audit_log(user, action, model_instance, changes=None, request=None):
    """Create an audit log entry."""
    if changes is None:
        changes = {}
    
    ip_address = None
    user_agent = ''
    
    if request:
        ip_address = get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
    
    AuditLog.objects.create(
        user=user,
        action=action,
        model_name=model_instance.__class__.__name__,
        object_id=str(model_instance.pk),
        object_repr=str(model_instance),
        changes=changes,
        ip_address=ip_address,
        user_agent=user_agent
    )


def get_client_ip(request):
    """Get client IP address from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


