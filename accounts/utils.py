from django.core.mail import send_mail
from django.urls import reverse
from django.conf import settings


def send_verification_email(request, user):

    verification_link = request.build_absolute_uri(
        reverse(
            "verify_email",
            args=[user.verification_token],
        )
    )

    send_mail(
        subject="Verify your DHARA Account",
        message=f"""
Hi {user.first_name},

Welcome to DHARA!

Please verify your account by clicking the link below.

{verification_link}

If you didn't create this account, please ignore this email.

Regards,
DHARA Team
""",
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[user.email],
        fail_silently=False,
    )