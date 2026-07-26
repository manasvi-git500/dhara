from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from cart.models import Cart, CartItem

from .models import Order, OrderItem
from django.shortcuts import get_object_or_404

from .razorpay_client import client
from django.conf import settings

@login_required
def checkout(request):

    cart = Cart.objects.filter(
        user=request.user
    ).first()

    if not cart:
        return redirect("cart")

    cart_items = CartItem.objects.filter(
        cart=cart
    ).select_related("product")

    if not cart_items.exists():
        return redirect("cart")

    total = Decimal("0.00")

    for item in cart_items:
        total += item.subtotal()

    if request.method == "POST":

        order = Order.objects.create(

            user=request.user,

            full_name=request.POST.get("full_name"),

            phone=request.POST.get("phone"),

            address=request.POST.get("address"),

            city=request.POST.get("city"),

            state=request.POST.get("state"),

            pincode=request.POST.get("pincode"),

            total_amount=total,

        )
        
        # Amount in paise
        amount = int(total * 100)

        razorpay_order = client.order.create({
            "amount": amount,
            "currency": "INR",
            "payment_capture": 1,
        })

        order.razorpay_order_id = razorpay_order["id"]
        order.save()
    
        for item in cart_items:

            OrderItem.objects.create(

                order=order,

                product=item.product,

                quantity=item.quantity,

                price=item.product.discount_price if item.product.discount_price else item.product.price,

            )

        return render(
            request,
            "orders/payment.html",
            {
                "order": order,
                "razorpay_order": razorpay_order,
                "razorpay_key": settings.RAZORPAY_KEY_ID,
                "amount": amount,
            },
        )

    context = {

        "cart_items": cart_items,

        "total": total,

    }

    return render(

        request,

        "orders/checkout.html",

        context,

    )


@login_required
def order_success(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(
        request,
        "orders/order_success.html",
        {
            "order": order
        }
    )

@login_required
def my_orders(request):

    orders = Order.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(
        request,
        "orders/my_orders.html",
        {
            "orders": orders
        }
    )

@login_required
def order_detail(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(
        request,
        "orders/order_detail.html",
        {
            "order": order
        }
    )

@login_required
def payment_success(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user,
    )
    
    cart = Cart.objects.filter(user=request.user).first()

    if cart:
        cart.items.all().delete()
        
    payment_id = request.GET.get("payment_id")
    signature = request.GET.get("signature")

    order.payment_status = "Paid"
    order.razorpay_payment_id = payment_id
    order.razorpay_signature = signature

    order.save()

    return redirect(
        "order_success",
        order_id=order.id,
    )