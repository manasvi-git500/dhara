from django.shortcuts import render

from products.models import Category, Product


def home(request):

    featured_products = Product.objects.filter(
        is_available=True,
        is_featured=True
    )

    latest_products = Product.objects.filter(
        is_available=True
    ).order_by("-created_at")[:8]

    categories = Category.objects.filter(
        is_active=True
    )

    context = {
        "featured_products": featured_products,
        "latest_products": latest_products,
        "categories": categories,
    }

    return render(
        request,
        "home.html",
        context
    )