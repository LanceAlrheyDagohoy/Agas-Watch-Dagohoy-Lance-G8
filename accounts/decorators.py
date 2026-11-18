from django.contrib.auth.decorators import user_passes_test
from .models import User

def resident_required(view_func):
    return user_passes_test(
        lambda user: user.is_authenticated and user.role == User.Role.RESIDENT,
        login_url="login",
    )(view_func)

def zone_manager_required(view_func):
    return user_passes_test(
        lambda user: user.is_authenticated and user.role == User.Role.ZONE_MANAGER,
        login_url="login",
    )(view_func)
