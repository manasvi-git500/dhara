from django.db import models
from django.conf import settings
from products.models import Product


class Order(models.Model):

    STATUS_CHOICES = (
        ("Pending", "Pending"),
        ("Confirmed", "Confirmed"),
        ("Packed", "Packed"),
        ("Shipped", "Shipped"),
        ("Delivered", "Delivered"),
        ("Cancelled", "Cancelled"),
    )

    PAYMENT_CHOICES = (
        ("Pending", "Pending"),
        ("Paid", "Paid"),
        ("Failed", "Failed"),
    )

    RETURN_STATUS = (
        ("Pending", "Pending"),
        ("Approved", "Approved"),
        ("Rejected", "Rejected"),
    )

    # ==========================
    # Customer Information
    # ==========================

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders",
    )

    full_name = models.CharField(max_length=150)

    phone = models.CharField(max_length=15)

    address = models.TextField()

    city = models.CharField(max_length=100)

    state = models.CharField(max_length=100)

    pincode = models.CharField(max_length=10)

    # ==========================
    # Order Information
    # ==========================

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending",
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_CHOICES,
        default="Pending",
    )

    estimated_delivery = models.DateField(
        blank=True,
        null=True,
    )

    # ==========================
    # Razorpay
    # ==========================

    razorpay_order_id = models.CharField(
        max_length=200,
        blank=True,
        null=True,
    )

    razorpay_payment_id = models.CharField(
        max_length=200,
        blank=True,
        null=True,
    )

    razorpay_signature = models.CharField(
        max_length=500,
        blank=True,
        null=True,
    )

    # ==========================
    # Timeline
    # ==========================

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    confirmed_at = models.DateTimeField(
        blank=True,
        null=True,
    )

    packed_at = models.DateTimeField(
        blank=True,
        null=True,
    )

    shipped_at = models.DateTimeField(
        blank=True,
        null=True,
    )

    delivered_at = models.DateTimeField(
        blank=True,
        null=True,
    )

    # ==========================
    # Cancellation
    # ==========================

    cancel_reason = models.TextField(
        blank=True,
        null=True,
    )

    cancelled_at = models.DateTimeField(
        blank=True,
        null=True,
    )

    # ==========================
    # Return
    # ==========================

    return_requested = models.BooleanField(
        default=False,
    )

    return_reason = models.TextField(
        blank=True,
        null=True,
    )

    returned_at = models.DateTimeField(
        blank=True,
        null=True,
    )

    return_status = models.CharField(
        max_length=20,
        choices=RETURN_STATUS,
        default="Pending",
    )

    def __str__(self):
        return f"Order #{self.id}"

class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
    )

    quantity = models.PositiveIntegerField(default=1)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    @property
    def subtotal(self):
        return self.quantity * self.price

    def __str__(self):
        return self.product.name