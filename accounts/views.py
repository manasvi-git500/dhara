from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import (
    UserRegistrationForm,
    UserLoginForm,
    UserUpdateForm,
)


# ==========================
# Register
# ==========================

def register_view(request):

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":

        form = UserRegistrationForm(request.POST, request.FILES)

        if form.is_valid():

            user = form.save()

            login(request, user)

            messages.success(
                request,
                "Account created successfully."
            )

            return redirect("home")

    else:

        form = UserRegistrationForm()

    return render(
        request,
        "accounts/register.html",
        {
            "form": form
        }
    )


# ==========================
# Login
# ==========================

from django.contrib.auth.views import LoginView


class UserLoginView(LoginView):

    template_name = "accounts/login.html"

    authentication_form = UserLoginForm

    redirect_authenticated_user = True


# ==========================
# Logout
# ==========================

@login_required
def logout_view(request):

    logout(request)

    messages.success(
        request,
        "Logged out successfully."
    )

    return redirect("home")


# ==========================
# Profile
# ==========================

@login_required
def profile_view(request):

    return render(
        request,
        "accounts/profile.html"
    )


# ==========================
# Edit Profile
# ==========================

@login_required
def edit_profile_view(request):

    if request.method == "POST":

        form = UserUpdateForm(
            request.POST,
            request.FILES,
            instance=request.user
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Profile updated successfully."
            )

            return redirect("profile")

    else:

        form = UserUpdateForm(
            instance=request.user
        )

    return render(
        request,
        "accounts/edit_profile.html",
        {
            "form": form
        }
    )