from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import Category, Product
from wishlist.models import Wishlist

def shop(request):

    products = Product.objects.filter(
        is_available=True
    )

    categories = Category.objects.filter(
        is_active=True
    )

    # ---------------- SEARCH ----------------

    search = request.GET.get("search")

    if search:
        products = products.filter(
            name__icontains=search
        )

    # ---------------- CATEGORY ----------------

    category_slug = request.GET.get("category")

    selected_category = None

    if category_slug:

        selected_category = get_object_or_404(
            Category,
            slug=category_slug
        )

        products = products.filter(
            category=selected_category
        )

    # ---------------- SORT ----------------

    sort = request.GET.get("sort")

    if sort == "price_low":

        products = products.order_by("price")

    elif sort == "price_high":

        products = products.order_by("-price")

    elif sort == "oldest":

        products = products.order_by("created_at")

    else:

        sort = "newest"

        products = products.order_by("-created_at")

    # ---------------- PAGINATION ----------------

    paginator = Paginator(products, 8)

    page_number = request.GET.get("page")

    page_obj = paginator.get_page(page_number)

    context = {

        "products": page_obj,

        "categories": categories,

        "search": search,

        "selected_category": selected_category,

        "sort": sort,

    }

    return render(
        request,
        "shop.html",
        context,
    )

def product_detail(request, slug):

    product = get_object_or_404(
        Product,
        slug=slug,
        is_available=True,
    )

    related_products = Product.objects.filter(
        category=product.category,
        is_available=True,
    ).exclude(
        id=product.id,
    )[:4]

    # Check whether product is already in wishlist
    is_in_wishlist = False

    if request.user.is_authenticated:
        is_in_wishlist = Wishlist.objects.filter(
            user=request.user,
            product=product
        ).exists()

    context = {
        "product": product,
        "related_products": related_products,
        "is_in_wishlist": is_in_wishlist,
    }

    return render(
        request,
        "product_detail.html",
        context,
    )