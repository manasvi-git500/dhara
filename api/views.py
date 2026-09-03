from django.db.models import Q, Avg
from django.shortcuts import get_object_or_404

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from products.models import Product, Category

from reviews.models import Review
from .serializers import ReviewSerializer

from .serializers import (
    ProductSerializer,
    CategorySerializer,
)


@api_view(["GET"])
def product_list(request):

    products = Product.objects.filter(
        is_available=True
    )

    # ---------------- SEARCH ----------------

    search = request.GET.get("search")

    if search:
        products = products.filter(
            Q(name__icontains=search)
            | Q(short_description__icontains=search)
            | Q(description__icontains=search)
        )

    # ---------------- CATEGORY ----------------

    category = request.GET.get("category")

    if category:
        products = products.filter(
            category__slug=category
        )

    # ---------------- PRICE RANGE ----------------

    min_price = request.GET.get("min_price")
    max_price = request.GET.get("max_price")

    if min_price:
        products = products.filter(
            price__gte=min_price
        )

    if max_price:
        products = products.filter(
            price__lte=max_price
        )

    # ---------------- RATING ----------------

    products = products.annotate(
        avg_rating=Avg("reviews__rating")
    )

    # ---------------- SORT ----------------

    sort = request.GET.get("sort", "newest")

    if sort == "oldest":

        products = products.order_by(
            "created_at"
        )

    elif sort == "price_low":

        products = products.order_by(
            "price"
        )

    elif sort == "price_high":

        products = products.order_by(
            "-price"
        )

    elif sort == "rating":

        products = products.order_by(
            "-avg_rating"
        )

    else:

        products = products.order_by(
            "-created_at"
        )

    serializer = ProductSerializer(
        products,
        many=True,
        context={"request": request},
    )

    return Response(
        serializer.data,
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
def product_detail(request, slug):

    product = get_object_or_404(
        Product,
        slug=slug,
        is_available=True,
    )

    serializer = ProductSerializer(
        product,
        context={"request": request},
    )

    return Response(
        serializer.data,
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
def category_list(request):

    categories = Category.objects.filter(
        is_active=True
    )

    serializer = CategorySerializer(
        categories,
        many=True,
        context={"request": request},
    )

    return Response(
        serializer.data,
        status=status.HTTP_200_OK,
    )
    
@api_view(["GET"])
def product_reviews(request, slug):

    product = get_object_or_404(
        Product,
        slug=slug,
        is_available=True,
    )

    reviews = Review.objects.filter(
        product=product,
        is_approved=True,
    ).select_related("user")

    serializer = ReviewSerializer(
        reviews,
        many=True,
    )

    return Response(
        serializer.data,
        status=status.HTTP_200_OK,
    )