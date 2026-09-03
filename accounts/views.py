from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.tokens import default_token_generator

from django.contrib.sites.shortcuts import get_current_site

from django.core.mail import EmailMessage

from django.shortcuts import render, redirect, get_object_or_404

from django.template.loader import render_to_string

from django.urls import reverse_lazy

from django.utils.encoding import force_bytes, force_str
from django.utils.http import (
    urlsafe_base64_encode,
    urlsafe_base64_decode,
)

from .forms import (
    UserRegistrationForm,
    UserLoginForm,
    UserUpdateForm,
    AddressForm,
    CustomPasswordChangeForm,
)

from .models import (
    CustomUser,
    Address,
)

from orders.models import Order
from wishlist.models import Wishlist
from reviews.models import Review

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

            user.is_active = True
            user.is_verified = False
            user.save()

            current_site = get_current_site(request)

            subject = "Verify your DHARA Account"

            message = render_to_string(
                "accounts/verification_email.html",
                {
                    "user": user,
                    "domain": current_site.domain,
                    "uid": urlsafe_base64_encode(force_bytes(user.pk)),
                    "token": default_token_generator.make_token(user),
                },
            )

            email = EmailMessage(
                subject,
                message,
                to=[user.email],
            )

            email.content_subtype = "html"
            email.send()

            messages.success(
                request,
                "Account created successfully. A verification email has been sent to your email address."
            )

            return redirect("login")

    else:

        form = UserRegistrationForm()

    return render(
        request,
        "accounts/register.html",
        {
            "form": form,
        },
    )


# ==========================
# Login
# ==========================

from django.contrib.auth.views import LoginView

class UserLoginView(LoginView):

    template_name = "accounts/login.html"

    authentication_form = UserLoginForm

    redirect_authenticated_user = True

    def form_valid(self, form):

        user = form.get_user()

        if not user.is_verified:

            messages.error(
                self.request,
                "Please verify your email first."
            )

            return redirect("login")

        return super().form_valid(form)


# ==========================
# Logout
# ==========================


@login_required
def logout_view(request):

    logout(request)

    messages.success(request, "Logged out successfully.")

    return redirect("home")


# ==========================
# Profile
# ==========================


@login_required
def profile_view(request):

    return render(
        request,
        "accounts/profile.html",
        {
            "user": request.user,
        },
    )


# ==========================
# Edit Profile
# ==========================


@login_required
def edit_profile_view(request):

    if request.method == "POST":

        form = UserUpdateForm(request.POST, request.FILES, instance=request.user)

        if form.is_valid():

            form.save()

            messages.success(request, "Profile updated successfully.")

            return redirect("profile")

    else:

        form = UserUpdateForm(instance=request.user)

    return render(request, "accounts/edit_profile.html", {"form": form})


@login_required
def dashboard(request):

    orders = Order.objects.filter(user=request.user)

    recent_orders = orders.order_by("-created_at")[:5]

    wishlist_count = Wishlist.objects.filter(user=request.user).count()

    reviews_count = Review.objects.filter(user=request.user).count()

    addresses = Address.objects.filter(user=request.user)

    default_address = addresses.filter(is_default=True).first()

    context = {
        "total_orders": orders.count(),
        "wishlist_count": wishlist_count,
        "reviews_count": reviews_count,
        "address_count": addresses.count(),
        "recent_orders": recent_orders,
        "default_address": default_address,
    }

    return render(
        request,
        "accounts/dashboard.html",
        context,
    )


@login_required
def my_orders(request):

    orders = Order.objects.filter(user=request.user).order_by("-created_at")

    return render(
        request,
        "account/my_orders.html",
        {
            "orders": orders,
        },
    )


@login_required
def order_detail(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user,
    )

    return render(
        request,
        "account/order_detail.html",
        {
            "order": order,
        },
    )


@login_required
def address_list(request):

    addresses = Address.objects.filter(user=request.user)

    return render(request, "accounts/address_list.html", {"addresses": addresses})


@login_required
def add_address(request):

    if request.method == "POST":

        form = AddressForm(request.POST)

        if form.is_valid():

            # Get submitted address without saving
            address = form.save(commit=False)

            # Assign logged-in user
            address.user = request.user

            # Normalize values for duplicate checking
            full_name = " ".join(address.full_name.split()).lower()
            phone = "".join(address.phone.split())
            address_text = " ".join(address.address.split()).lower()
            city = " ".join(address.city.split()).lower()
            state = " ".join(address.state.split()).lower()
            pincode = "".join(address.pincode.split())

            # Check whether same address already exists
            existing_addresses = Address.objects.filter(
                user=request.user
            )

            duplicate = False

            for existing in existing_addresses:

                existing_full_name = " ".join(
                    existing.full_name.split()
                ).lower()

                existing_phone = "".join(
                    existing.phone.split()
                )

                existing_address = " ".join(
                    existing.address.split()
                ).lower()

                existing_city = " ".join(
                    existing.city.split()
                ).lower()

                existing_state = " ".join(
                    existing.state.split()
                ).lower()

                existing_pincode = "".join(
                    existing.pincode.split()
                )

                if (
                    full_name == existing_full_name
                    and phone == existing_phone
                    and address_text == existing_address
                    and city == existing_city
                    and state == existing_state
                    and pincode == existing_pincode
                ):
                    duplicate = True
                    break

            if duplicate:

                messages.error(
                    request,
                    "This address is already saved in your addresses."
                )

                return redirect("address_list")

            # First address automatically becomes default
            if not Address.objects.filter(
                user=request.user
            ).exists():

                address.is_default = True

            # User selected this address as default
            elif address.is_default:

                Address.objects.filter(
                    user=request.user
                ).update(is_default=False)

            # Save address
            address.save()

            messages.success(
                request,
                "Address added successfully."
            )

            next_url = request.GET.get("next")

            if next_url:
                return redirect(next_url)

            return redirect("address_list")

    else:

        form = AddressForm()

    return render(
        request,
        "accounts/add_address.html",
        {
            "form": form,
        },
    )

@login_required
def edit_address(request, id):

    address = get_object_or_404(
        Address,
        id=id,
        user=request.user,
    )

    if request.method == "POST":

        if request.POST.get("is_default"):

            Address.objects.filter(
                user=request.user
            ).update(is_default=False)

            address.is_default = True

        address.full_name = request.POST.get("full_name")
        address.phone = request.POST.get("phone")
        address.address = request.POST.get("address")
        address.city = request.POST.get("city")
        address.state = request.POST.get("state")
        address.pincode = request.POST.get("pincode")

        address.save()

        messages.success(
            request,
            "Address updated successfully."
        )

        next_url = request.GET.get("next")

        if next_url:
            return redirect(next_url)

        return redirect("address_list")

    return render(
        request,
        "accounts/edit_address.html",
        {
            "address": address,
        },
    )

@login_required
def delete_address(request, id):

    address = get_object_or_404(
        Address,
        id=id,
        user=request.user,
    )

    addresses = Address.objects.filter(user=request.user)

    # Don't allow deleting the only address
    if addresses.count() == 1:

        messages.error(
            request,
            "You must have at least one address."
        )

        return redirect("address_list")

    was_default = address.is_default

    address.delete()

    # If deleted address was default,
    # make another one default automatically
    if was_default:

        new_default = Address.objects.filter(
            user=request.user
        ).first()

        if new_default:

            new_default.is_default = True
            new_default.save()

    messages.success(
        request,
        "Address deleted successfully."
    )
    
    next_url = request.GET.get("next")
    
    if next_url:
        return redirect(next_url)
    
    return redirect("address_list")

@login_required
def make_default_address(request, id):

    address = get_object_or_404(
        Address,
        id=id,
        user=request.user,
    )

    # Remove previous default
    Address.objects.filter(
        user=request.user
    ).update(is_default=False)

    # Set new default
    address.is_default = True
    address.save()

    messages.success(
        request,
        "Default address updated successfully."
    )

    next_url = request.GET.get("next")

    if next_url:
        return redirect(next_url)

    return redirect("address_list")
    
def verify_email(request, uidb64, token):

    try:

        uid = force_str(urlsafe_base64_decode(uidb64))

        user = CustomUser.objects.get(pk=uid)

    except (
        TypeError,
        ValueError,
        OverflowError,
        CustomUser.DoesNotExist,
    ):

        user = None

    if user and default_token_generator.check_token(user, token):

        user.is_verified = True
        user.save()

        messages.success(
            request,
            "Email verified successfully. Please login."
        )

        return redirect("login")

    messages.error(
        request,
        "Verification link is invalid or has expired."
    )

    return redirect("login")
class UserPasswordChangeView(PasswordChangeView):

    template_name = "accounts/change_password.html"
    
    form_class = CustomPasswordChangeForm

    success_url = reverse_lazy("profile")

    def form_valid(self, form):

        messages.success(
            self.request,
            "Password changed successfully."
        )

        return super().form_valid(form)
    
def resend_verification(request):

    if request.method == "POST":

        email = request.POST.get("email")

        try:

            user = CustomUser.objects.get(email=email)

            if user.is_verified:

                messages.info(
                    request,
                    "Your email is already verified."
                )

                return redirect("login")

            current_site = get_current_site(request)

            subject = "Verify your DHARA Account"

            message = render_to_string(
                "accounts/verification_email.html",
                {
                    "user": user,
                    "domain": settings.SITE_DOMAIN,
                    "uid": urlsafe_base64_encode(force_bytes(user.pk)),
                    "token": default_token_generator.make_token(user),
                },
            )

            email_message = EmailMessage(
                subject,
                message,
                to=[user.email],
            )

            email_message.content_subtype = "html"

            email_message.send()

            messages.success(
                request,
                "Verification email sent successfully."
            )

        except CustomUser.DoesNotExist:

            messages.error(
                request,
                "No account found with that email."
            )

        return redirect("login")

    return render(
        request,
        "accounts/resend_verification.html",
    )