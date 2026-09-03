from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings


def send_order_email(order, subject, template_name):

    html = render_to_string(
        template_name,
        {
            "order": order,
        },
    )

    email = EmailMultiAlternatives(
        subject,
        "",
        settings.DEFAULT_FROM_EMAIL,
        [order.user.email],
    )

    email.attach_alternative(
        html,
        "text/html",
    )

    email.send()