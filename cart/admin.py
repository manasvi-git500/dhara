from django.contrib import admin

from .models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "total_items_display",
        "subtotal_display",
        "updated_at",
    )

    search_fields = (
        "user__username",
        "user__email",
    )

    inlines = [CartItemInline]

    def total_items_display(self, obj):
        return obj.total_items

    total_items_display.short_description = "Items"

    def subtotal_display(self, obj):
        return f"₹ {obj.subtotal}"

    subtotal_display.short_description = "Subtotal"


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):

    list_display = (
        "cart",
        "product",
        "quantity",
        "total_price_display",
    )

    list_filter = (
        "product",
    )

    search_fields = (
        "product__name",
    )

    def total_price_display(self, obj):
        return f"₹ {obj.total_price}"

    total_price_display.short_description = "Total Price"