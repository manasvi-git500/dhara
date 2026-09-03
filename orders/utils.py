from django.core.mail import EmailMessage
from django.template.loader import render_to_string


def send_order_status_email(order):

    subject = f"Your DHARA Order #{order.id} has been {order.status}"

    message = render_to_string(
        "emails/order_status_email.html",
        {
            "order": order,
        },
    )

    email = EmailMessage(
        subject,
        message,
        to=[order.user.email],
    )

    email.content_subtype = "html"

    email.send()