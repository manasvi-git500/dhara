from django.shortcuts import render, redirect, get_object_or_404

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.utils import timezone

from django.db.models import Sum,Avg
from orders.models import Order, OrderItem

from datetime import timedelta
import json

from django.contrib.auth import get_user_model

from products.models import Product
from orders.models import Order

from orders.emails import send_order_email

User = get_user_model()


@staff_member_required
def dashboard(request):

    total_products = Product.objects.count()

    total_users = User.objects.count()

    total_orders = Order.objects.count()

    revenue = (
        Order.objects.filter(payment_status="Paid")
        .aggregate(total=Sum("total_amount"))["total"]
        or 0
    )
    
    today = timezone.now().date()

    today_revenue = (
        Order.objects.filter(
            payment_status="Paid",
            created_at__date=today,
        ).aggregate(
            total=Sum("total_amount")
        )["total"] or 0
    )
    
    month_revenue = (
        Order.objects.filter(
            payment_status="Paid",
            created_at__year=today.year,
            created_at__month=today.month,
        ).aggregate(
            total=Sum("total_amount")
        )["total"] or 0
    )
    
    year_revenue = (
        Order.objects.filter(
            payment_status="Paid",
            created_at__year=today.year,
        ).aggregate(
            total=Sum("total_amount")
        )["total"] or 0
    )
    
    average_order_value = (
        Order.objects.filter(
            payment_status="Paid",
        ).aggregate(
            avg=Avg("total_amount")
        )["avg"] or 0
    )
    
    today = timezone.now().date()

    dates = []
    revenues = []
    orders_count = []
    
    for i in range(6, -1, -1):
    
        day = today - timedelta(days=i)
    
        dates.append(day.strftime("%d %b"))
    
        revenue = (
            Order.objects.filter(
                payment_status="Paid",
                created_at__date=day,
            ).aggregate(
                total=Sum("total_amount")
            )["total"]
            or 0
        )
    
        revenues.append(float(revenue))
    
        orders = Order.objects.filter(
            created_at__date=day
        ).count()
    
        orders_count.append(orders)
        
    pending_orders = Order.objects.filter(status="Pending").count()

    delivered_orders = Order.objects.filter(status="Delivered").count()

    cancelled_orders = Order.objects.filter(status="Cancelled").count()

    return_requests = Order.objects.filter(
        return_requested=True
    ).count()

    recent_orders = Order.objects.order_by("-created_at")[:10]

    low_stock_products = Product.objects.filter(stock__lte=5).order_by("stock")
    
    best_selling_products = (
        OrderItem.objects
        .filter(order__payment_status="Paid")
        .values(
            "product__id",
            "product__name",
        )
        .annotate(
            total_sold=Sum("quantity"),
        )
        .order_by("-total_sold")[:5]
    )

    context = {

        "total_products": total_products,

        "total_users": total_users,

        "total_orders": total_orders,

        "revenue": revenue,

        "pending_orders": pending_orders,

        "delivered_orders": delivered_orders,

        "cancelled_orders": cancelled_orders,

        "return_requests": return_requests,

        "recent_orders": recent_orders,

        "low_stock_products": low_stock_products,
        
        "best_selling_products": best_selling_products,
        
        "today_revenue": today_revenue,

        "month_revenue": month_revenue,
        
        "year_revenue": year_revenue,
        
        "average_order_value": average_order_value,
        
        "chart_dates": json.dumps(dates),

        "chart_revenues": json.dumps(revenues),
    
        "chart_orders": json.dumps(orders_count),

    }

    return render(
        request,
        "admin_panel/dashboard.html",
        context,
    )

# ===============================
# Order List
# ===============================

@staff_member_required
def order_list(request):

    orders = Order.objects.order_by("-created_at")

    return render(
        request,
        "admin_panel/orders/order_list.html",
        {
            "orders": orders,
        },
    )


# ===============================
# Order Detail
# ===============================

@staff_member_required
def order_detail(request, id):

    order = get_object_or_404(
        Order,
        id=id,
    )

    return render(
        request,
        "admin_panel/orders/order_detail.html",
        {
            "order": order,
            "statuses": Order.STATUS_CHOICES,
        },
    )


# ===============================
# Update Order Status
# ===============================

@staff_member_required
def update_order_status(request, id):

    order = get_object_or_404(
        Order,
        id=id,
    )

    if request.method == "POST":

        old_status = order.status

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

        elif status == "Cancelled" and old_status != "Cancelled":

            order.cancelled_at = now

            # Restore stock only once
            for item in order.items.all():
                item.product.stock += item.quantity
                item.product.save()

        order.save()

        # Send status-specific email
        if status == "Confirmed":

            send_order_email(
                order,
                "DHARA - Order Confirmed",
                "emails/order_confirmed.html",
            )

        elif status == "Packed":

            send_order_email(
                order,
                "DHARA - Order Packed",
                "emails/order_packed.html",
            )

        elif status == "Shipped":

            send_order_email(
                order,
                "DHARA - Order Shipped",
                "emails/order_shipped.html",
            )

        elif status == "Delivered":

            send_order_email(
                order,
                "DHARA - Order Delivered",
                "emails/order_delivered.html",
            )

        elif status == "Cancelled":

            send_order_email(
                order,
                "DHARA - Order Cancelled",
                "emails/order_cancelled.html",
            )

        messages.success(
            request,
            "Order updated successfully."
        )

    return redirect(
        "admin_order_detail",
        id=order.id,
    )
    
# ===============================
# Return Detail
# ===============================

@staff_member_required
def return_detail(request, id):

    order = get_object_or_404(
        Order,
        id=id,
    )

    return render(
        request,
        "admin_panel/orders/return_detail.html",
        {
            "order": order,
        },
    )
    
@staff_member_required
def return_requests(request):

    orders = Order.objects.filter(
        return_requested=True
    ).order_by("-returned_at")

    return render(
        request,
        "admin_panel/orders/return_requests.html",
        {
            "orders": orders,
        },
    )
    
@staff_member_required
def update_return_status(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
    )

    if request.method == "POST":

        status = request.POST.get("status")

        order.return_status = status

        if (
            status == "Approved"
            and order.return_status != "Approved"
        ):
            # restore stock

            for item in order.items.all():

                item.product.stock += item.quantity

                item.product.save()

        order.save()

        send_order_email(
            order,
            f"DHARA - Return {status}",
            "emails/return_status.html",
        )

        messages.success(
            request,
            "Return updated successfully."
        )

    return redirect("return_requests")