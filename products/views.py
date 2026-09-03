from django.core.paginator import Paginator
from django.db.models import Q, Avg
from django.shortcuts import get_object_or_404, render

from .models import Category, Product
from reviews.models import Review
from wishlist.models import Wishlist
from orders.models import OrderItem


def shop(request):

    products = Product.objects.filter(is_available=True)

    categories = Category.objects.filter(is_active=True)

    # ---------------- SEARCH ----------------

    search = request.GET.get("search")

    if search:

        products = products.filter(
            Q(name__icontains=search)
            | Q(short_description__icontains=search)
            | Q(description__icontains=search)
        )

    # ---------------- CATEGORY ----------------

    category_slug = request.GET.get("category")

    selected_category = None

    if category_slug:

        selected_category = get_object_or_404(Category, slug=category_slug)

        products = products.filter(category=selected_category)

    # ---------------- PRICE FILTER ----------------

    min_price = request.GET.get("min_price")

    max_price = request.GET.get("max_price")

    if min_price:

        products = products.filter(price__gte=min_price)

    if max_price:

        products = products.filter(price__lte=max_price)

    # ---------------- RATING ----------------

    products = products.annotate(avg_rating=Avg("reviews__rating"))

    # ---------------- SORT ----------------

    sort = request.GET.get("sort")

    if sort == "price_low":

        products = products.order_by("price")

    elif sort == "price_high":

        products = products.order_by("-price")

    elif sort == "rating":
    
        products = products.annotate(
            avg_rating=Avg("reviews__rating")
        ).order_by("-avg_rating")
        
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

        "min_price": min_price,

        "max_price": max_price,
    }

    return render(
        request,
        "products/shop.html",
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
        id=product.id
    )[:4]

    reviews = Review.objects.filter(
        product=product,
        is_approved=True,
    ).select_related(
        "user"
    )

    for review in reviews:

        review.verified = OrderItem.objects.filter(
            order__user=review.user,
            order__status="Delivered",
            order__payment_status="Paid",
            product=product,
        ).exists()

    review_count = reviews.count()

    average_rating = reviews.aggregate(
        Avg("rating")
    )["rating__avg"] or 0

    rounded_rating = round(average_rating)

    is_in_wishlist = False

    if request.user.is_authenticated:

        is_in_wishlist = Wishlist.objects.filter(
            user=request.user,
            product=product,
        ).exists()

    can_review = False

    if request.user.is_authenticated:

        can_review = OrderItem.objects.filter(
            order__user=request.user,
            order__status="Delivered",
            order__payment_status="Paid",
            product=product,
        ).exists()

    context = {
        "product": product,
        "related_products": related_products,
        "is_in_wishlist": is_in_wishlist,
        "reviews": reviews,
        "review_count": review_count,
        "average_rating": average_rating,
        "rounded_rating": rounded_rating,
        "can_review": can_review,
    }

    return render(
        request,
        "product_detail.html",
        context,
    )
