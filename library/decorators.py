"""
Library Decorators – Campus Library Desk
Custom access-control decorators for role-based permissions.
"""

from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def login_required_custom(view_func):
    """
    Redirect unauthenticated users to the login page.
    """
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in to access this page.")
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return _wrapped


def librarian_required(view_func):
    """
    Allow only users with the 'librarian' role to access the view.
    Students and unauthenticated users are redirected with an error message.
    """
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in to access this page.")
            return redirect('login')
        try:
            profile = request.user.profile
            if not profile.is_librarian():
                messages.error(request, "Access denied. This page is for librarians only.")
                return redirect('student_dashboard')
        except Exception:
            messages.error(request, "Access denied.")
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return _wrapped


def student_required(view_func):
    """
    Allow only users with the 'student' role to access the view.
    Librarians and unauthenticated users are redirected.
    """
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in to access this page.")
            return redirect('login')
        try:
            profile = request.user.profile
            if not profile.is_student():
                messages.error(request, "Access denied. This page is for students only.")
                return redirect('librarian_dashboard')
        except Exception:
            messages.error(request, "Access denied.")
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return _wrapped
