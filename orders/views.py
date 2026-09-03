import json
import razorpay

from django.views.decorators.csrf import csrf_exempt
from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from cart.models import Cart, CartItem

from .models import Order, OrderItem
from django.shortcuts import get_object_or_404

from .razorpay_client import client
from django.conf import settings

from django.http import HttpResponse
from .pdf import build_invoice

from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import *

from reportlab.lib.styles import getSampleStyleSheet
from accounts.models import Address
from django.contrib import messages

from django.utils import timezone

from django.contrib.admin.views.decorators import staff_member_required
from .emails import send_order_email


@login_required
def checkout(request):

    cart = Cart.objects.filter(user=request.user).first()

    if not cart:
        return redirect("cart")

    cart_items = CartItem.objects.filter(cart=cart).select_related("product")

    if not cart_items.exists():
        return redirect("cart")

    total = Decimal("0.00")

    for item in cart_items:
        total += item.subtotal()

    if not Address.objects.filter(user=request.user).exists():
        return redirect("add_address")

    addresses = Address.objects.filter(user=request.user).order_by(
        "-is_default",
        "-created_at",
    )

    if request.method == "POST":

        selected_address = get_object_or_404(
            Address,
            id=request.POST.get("address_id"),
            user=request.user,
        )

        # Check stock
        for item in cart_items:

            if item.quantity > item.product.stock:

                messages.error(
                    request,
                    f"Only {item.product.stock} item(s) of '{item.product.name}' are available.",
                )

                return redirect("cart")

        # Create Pending Order
        order = Order.objects.create(
            user=request.user,
            full_name=selected_address.full_name,
            phone=selected_address.phone,
            address=selected_address.address,
            city=selected_address.city,
            state=selected_address.state,
            pincode=selected_address.pincode,
            total_amount=total,
            payment_status="Pending",
            status="Pending",
        )

        amount = int(total * 100)

        razorpay_order = client.order.create(
            {
                "amount": amount,
                "currency": "INR",
                "payment_capture": 1,
            }
        )

        order.razorpay_order_id = razorpay_order["id"]
        order.save()

        return render(
            request,
            "orders/payment.html",
            {
                "order": order,
                "amount": amount,
                "razorpay_order": razorpay_order,
                "razorpay_key": settings.RAZORPAY_KEY_ID,
            },
        )

    return render(
        request,
        "orders/checkout.html",
        {
            "cart_items": cart_items,
            "total": total,
            "addresses": addresses,
        },
    )


@login_required
def order_success(request, order_id):

    order = get_object_or_404(Order, id=order_id, user=request.user)

    return render(request, "orders/order_success.html", {"order": order})


@login_required
def my_orders(request):

    orders = Order.objects.filter(user=request.user).order_by("-created_at")

    return render(request, "orders/my_orders.html", {"orders": orders})


@login_required
def order_detail(request, order_id):

    order = get_object_or_404(Order, id=order_id, user=request.user)

    return render(request, "orders/order_detail.html", {"order": order})

@login_required
def payment_success(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user,
    )

    if order.payment_status == "Paid":
        return redirect(
            "order_success",
            order_id=order.id,
        )

    payment_id = request.GET.get("payment_id")
    razorpay_order_id = request.GET.get("order_id")
    signature = request.GET.get("signature")

    # ------------------------
    # Verify Razorpay Signature
    # ------------------------

    params = {
        "razorpay_order_id": razorpay_order_id,
        "razorpay_payment_id": payment_id,
        "razorpay_signature": signature,
    }

    try:

        client.utility.verify_payment_signature(params)

    except Exception:

        order.payment_status = "Failed"
        order.save()

        messages.error(
            request,
            "Payment verification failed.",
        )

        return redirect("checkout")

    # ------------------------
    # Create Order Items
    # ------------------------

    cart = get_object_or_404(
        Cart,
        user=request.user,
    )

    cart_items = CartItem.objects.filter(cart=cart)

    for item in cart_items:

        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=(
                item.product.discount_price
                if item.product.discount_price
                else item.product.price
            ),
        )

    # ------------------------
    # Reduce Stock
    # ------------------------

    for item in order.items.all():

        item.product.stock -= item.quantity

        item.product.save()

    # ------------------------
    # Update Order
    # ------------------------

    order.payment_status = "Paid"

    order.status = "Confirmed"

    order.confirmed_at = timezone.now()

    order.razorpay_payment_id = payment_id

    order.razorpay_signature = signature

    order.save()

    # ------------------------
    # Empty Cart
    # ------------------------

    cart.items.all().delete()

    # ------------------------
    # Emails
    # ------------------------

    send_order_email(
        order,
        "DHARA - Order Placed Successfully",
        "emails/orders_placed.html",
    )

    send_order_email(
        order,
        "DHARA - Payment Successful",
        "emails/payment_success.html",
    )

    messages.success(
        request,
        "Payment Successful!",
    )

    return redirect(
        "order_success",
        order_id=order.id,
    )
    
@login_required
def return_order(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user,
    )

    if order.status != "Delivered":

        messages.error(request, "Only delivered orders can be returned.")

        return redirect(
            "order_detail",
            order_id=order.id,
        )

    if order.return_requested:

        messages.info(request, "Return request already submitted.")

        return redirect(
            "order_detail",
            order_id=order.id,
        )

    if request.method == "POST":

        order.return_requested = True

        order.return_reason = request.POST.get("reason")

        order.returned_at = timezone.now()

        order.save()
        
        send_order_email(
           order,
           "DHARA - Return Request Received",
           "emails/return_requested.html",
        )

        # Later we will send email here
        # send_return_request_email(order)

        messages.success(
            request,
            "Your return request has been submitted successfully. Our support team will review it shortly.",
        )

        return redirect(
            "order_detail",
            order_id=order.id,
        )

    return render(
        request,
        "orders/return_order.html",
        {
            "order": order,
        },
    )


@staff_member_required
def admin_order_list(request):

    orders = Order.objects.all().order_by("-created_at")

    return render(
        request,
        "admin_panel/orders/order_list.html",
        {
            "orders": orders,
        },
    )


@staff_member_required
def admin_order_detail(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
    )

    return render(
        request,
        "admin_panel/orders/order_detail.html",
        {
            "order": order,
            "statuses": Order.STATUS_CHOICES,
        },
    )


@staff_member_required
def update_order_status(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
    )

    if request.method == "POST":

        status = request.POST.get("status")

        order.status = status

        now = timezone.now()

        if status == "Confirmed" and not order.confirmed_at:
            order.confirmed_at = now

        elif status == "Packed" and not order.packed_at:
            order.packed_at = now

        elif status == "Shipped" and not order.shipped_at:
            order.shipped_at = now

        elif status == "Delivered" and not order.delivered_at:
            order.delivered_at = now

        elif status == "Cancelled" and not order.cancelled_at:
            order.cancelled_at = now

        order.save()

        messages.success(request, "Order updated successfully.")

    return redirect(
        "admin_order_detail",
        order_id=order.id,
    )


@login_required
def download_invoice(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user,
    )

    response = HttpResponse(content_type="application/pdf")

    response["Content-Disposition"] = f'attachment; filename="Invoice_{order.id}.pdf"'

    build_invoice(
        order,
        response,
    )

    return response


@login_required
def cancel_order(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user,
    )

    if order.status not in ["Pending", "Confirmed"]:

        messages.error(request, "This order can no longer be cancelled.")

        return redirect(
            "order_detail",
            order.id,
        )

    if request.method == "POST":

        reason = request.POST.get("reason")

        order.status = "Cancelled"

        order.cancel_reason = reason

        order.cancelled_at = timezone.now()
    
    # Restore stock
    
        for item in order.items.all():
    
            item.product.stock += item.quantity
    
            item.product.save()
    
        order.save()

        messages.success(request, "Order cancelled successfully.")

        return redirect(
            "order_detail",
            order.id,
        )

    return render(
        request,
        "orders/cancel_order.html",
        {
            "order": order,
        },
    )


@csrf_exempt
def razorpay_webhook(request):

    webhook_secret = settings.RAZORPAY_WEBHOOK_SECRET

    body = request.body

    signature = request.headers.get("X-Razorpay-Signature")

    try:

        client.utility.verify_webhook_signature(
            body,
            signature,
            webhook_secret,
        )

    except razorpay.errors.SignatureVerificationError:

        return HttpResponse(status=400)

    payload = json.loads(body)

    event = payload["event"]

    if event == "payment.captured":

        payment = payload["payload"]["payment"]["entity"]

        razorpay_order_id = payment["order_id"]

        payment_id = payment["id"]

        order = Order.objects.get(
            razorpay_order_id=razorpay_order_id
        )

        if order.payment_status != "Paid":

            order.payment_status = "Paid"

            order.status = "Confirmed"

            order.razorpay_payment_id = payment_id

            order.save()

            send_order_email(
                order,
                "DHARA - Payment Successful",
                "emails/payment_success.html",
            )

    return HttpResponse(status=200)