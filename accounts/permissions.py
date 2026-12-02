from django.core.exceptions import PermissionDenied
from .models import User

def is_organizer(user):
    return user.is_authenticated and user.role == User.Role.ORGANIZER

def require_organizer(user):
    if not is_organizer(user):
        raise PermissionDenied('Only an organizer may perform this action.')

def require_session_access(user, session):
    if not user.is_authenticated or not (is_organizer(user) or session.assignments.filter(user=user).exists()):
        raise PermissionDenied('You are not assigned to this session.')
