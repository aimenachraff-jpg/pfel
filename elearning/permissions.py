"""Server-side authorization helpers (permissions are NOT only hidden in the UI)."""
from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from .models import Course, Enrollment


def role_required(*roles):
    def deco(view):
        @wraps(view)
        @login_required
        def wrapper(request, *a, **kw):
            if request.user.role not in roles:
                raise PermissionDenied
            return view(request, *a, **kw)
        return wrapper
    return deco


def owned_course(request, pk):
    """Course managed by the current teacher (admins may manage any course)."""
    course = get_object_or_404(Course, pk=pk)
    if request.user.is_admin_role or course.teacher_id == request.user.id:
        return course
    raise PermissionDenied


def accessible_course(request, pk):
    """Course readable by its teacher, an admin, or an enrolled student (published only)."""
    course = get_object_or_404(Course, pk=pk)
    u = request.user
    if u.is_admin_role or course.teacher_id == u.id:
        return course
    if u.is_student and course.is_published and Enrollment.objects.filter(student=u, course=course).exists():
        return course
    raise PermissionDenied
