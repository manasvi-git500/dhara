from django.contrib import admin
from django.utils.html import format_html

from .models import Category, Product, ProductImage


# -------------------------
# Product Images Inline
# -------------------------

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


# -------------------------
# Category Admin
# -------------------------

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
    )

    search_fields = (
        "name",
    )

    prepopulated_fields = {
        "slug": ("name",)
    }


# -------------------------
# Product Admin
# -------------------------

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        "image_preview",
        "name",
        "category",
        "price",
        "stock",
        "is_available",
        "is_featured",
    )

    list_filter = (
        "category",
        "is_available",
        "is_featured",
    )

    search_fields = (
        "name",
        "sku",
    )

    list_editable = (
        "price",
        "stock",
        "is_available",
        "is_featured",
    )

    prepopulated_fields = {
        "slug": ("name",)
    }

    inlines = [
        ProductImageInline,
    ]

    def image_preview(self, obj):

        if obj.image:

            return format_html(
                '<img src="{}" width="60" height="60" style="border-radius:8px;">',
                obj.image.url
            )

        return "-"

    image_preview.short_description = "Image"


# -------------------------
# Product Image Admin
# -------------------------

@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):

    list_display = (
        "product",
        "is_primary",
    )

    list_filter = (
        "is_primary",
    )