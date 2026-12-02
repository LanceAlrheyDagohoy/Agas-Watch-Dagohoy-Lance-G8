
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import User


def role_required(required_role):
    def decorator(view_func):

        @login_required
        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):

            if request.user.role != required_role:
                raise PermissionDenied(
                    "You do not have permission to access this page."
                )

            return view_func(request, *args, **kwargs)

        return wrapped_view

    return decorator


def resident_required(view_func):
    return role_required(User.Role.RESIDENT)(view_func)


def zone_manager_required(view_func):
    return role_required(User.Role.ZONE_MANAGER)(view_func)
