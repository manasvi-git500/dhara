from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import Wishlist
from products.models import Product

from django.contrib.auth.decorators import login_required

from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404

from products.models import Product
from .models import Wishlist

@login_required
def wishlist(request):

    wishlist_items = Wishlist.objects.filter(
        user=request.user
    ).select_related("product")

    return render(
        request,
        "wishlist/wishlist.html",
        {
            "wishlist_items": wishlist_items
        },
    )


@login_required
def add_to_wishlist(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    Wishlist.objects.get_or_create(
        user=request.user,
        product=product,
    )

    return redirect("product_detail", slug=product.slug)


@login_required
def remove_from_wishlist(request, product_id):

    Wishlist.objects.filter(
        user=request.user,
        product_id=product_id,
    ).delete()

    return redirect("wishlist")

@login_required
def clear_wishlist(request):

    Wishlist.objects.filter(
        user=request.user
    ).delete()

    return redirect("wishlist")

@login_required
def toggle_wishlist(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    wishlist_item = Wishlist.objects.filter(
        user=request.user,
        product=product,
    )

    if wishlist_item.exists():
        wishlist_item.delete()
    else:
        Wishlist.objects.create(
            user=request.user,
            product=product,
        )

    return redirect("product_detail", slug=product.slug)

@login_required
def ajax_toggle_wishlist(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    wishlist_item = Wishlist.objects.filter(
        user=request.user,
        product=product,
    ).first()

    if wishlist_item:

        wishlist_item.delete()

        in_wishlist = False
        message = "Removed from wishlist"

    else:

        Wishlist.objects.create(
            user=request.user,
            product=product,
        )

        in_wishlist = True
        message = "Added to wishlist"

    wishlist_count = Wishlist.objects.filter(
        user=request.user
    ).count()

    return JsonResponse({
        "success": True,
        "message": message,
        "wishlist_count": wishlist_count,
        "in_wishlist": in_wishlist,
    })