from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .decorators import resident_required, zone_manager_required
from .forms import RegistrationForm, ProfileForm
from .models import User

def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your Agas-Watch account was created successfully.")
            return redirect("dashboard")
        messages.error(request, "Please correct the errors below.")
    else:
        form = RegistrationForm()
    return render(request, "accounts/register.html", {"form": form})

@login_required
def dashboard_redirect(request):
    if request.user.role == User.Role.ZONE_MANAGER:
        return redirect("manager_dashboard")
    return redirect("resident_dashboard")

@resident_required
def resident_dashboard(request):
    return render(request, "accounts/resident_dashboard.html")

@zone_manager_required
def manager_dashboard(request):
    return render(request, "accounts/manager_dashboard.html")

@login_required
def profile_view(request):
    return render(request, "accounts/profile.html")

@login_required
def profile_edit(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile was updated successfully.")
            return redirect("profile")
        messages.error(request, "Please correct the errors below.")
    else:
        form = ProfileForm(instance=request.user)
    return render(request, "accounts/profile_edit.html", {"form": form})
