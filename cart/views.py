from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from products.models import Product
from .models import Cart, CartItem

from django.http import JsonResponse
from django.views.decorators.http import require_POST

@login_required
def cart(request):

    cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    items = cart.items.all()

    subtotal = sum(item.subtotal() for item in items)

    shipping = 0 if subtotal >= 499 else 50

    total = subtotal + shipping

    context = {

        "cart": cart,

        "items": items,

        "subtotal": subtotal,

        "shipping": shipping,

        "total": total,

    }

    return render(request, "cart/cart.html", context)

@login_required
def add_to_cart(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    item, created = CartItem.objects.get_or_create(

        cart=cart,

        product=product,

    )

    if not created:

        if item.quantity < product.stock:

            item.quantity += 1

            item.save()

    return redirect("cart")

@login_required
def increase_quantity(request, item_id):

    item = get_object_or_404(

        CartItem,

        id=item_id,

        cart__user=request.user,

    )

    if item.quantity < item.product.stock:

        item.quantity += 1

        item.save()

    return redirect("cart")

@login_required
def decrease_quantity(request, item_id):

    item = get_object_or_404(
        CartItem,
        id=item_id,
        cart__user=request.user
    )

    if item.quantity > 1:

        item.quantity -= 1

        item.save()

    else:

        item.delete()

    return redirect("cart")

@login_required
def remove_from_cart(request, item_id):

    item = get_object_or_404(
        CartItem,
        id=item_id,
        cart__user=request.user
    )

    item.delete()

    return redirect("cart")

@login_required
def ajax_add_to_cart(request, product_id):

    if request.method != "POST":
        return JsonResponse({"success": False})

    product = get_object_or_404(Product, id=product_id)

    quantity = int(request.POST.get("quantity", 1))

    # Get/Create Cart
    cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    # Get/Create CartItem
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
    )

    if not created:
        cart_item.quantity += quantity
    else:
        cart_item.quantity = quantity

    cart_item.save()

    cart_count = cart.items.count()

    return JsonResponse({
        "success": True,
        "message": "Product added to cart!",
        "cart_count": cart_count,
    })