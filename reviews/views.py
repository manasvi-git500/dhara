from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from orders.models import OrderItem
from products.models import Product

from .forms import ReviewForm
from .models import Review


@login_required
def add_review(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
    )

    # User must have purchased AND received the product
    purchased = OrderItem.objects.filter(
        order__user=request.user,
        order__status="Delivered",
        product=product,
    ).exists()

    if not purchased:

        messages.error(
            request,
            "You can review only products you have purchased and received."
        )

        return redirect(
            "product_detail",
            slug=product.slug,
        )

    # Check if user already reviewed this product
    review = Review.objects.filter(
        user=request.user,
        product=product,
    ).first()

    if request.method == "POST":

        form = ReviewForm(
            request.POST,
            instance=review,
        )

        if form.is_valid():

            review = form.save(commit=False)

            review.user = request.user

            review.product = product

            review.save()

            if review.pk:

                messages.success(
                    request,
                    "Your review has been saved successfully."
                )

            return redirect(
                "product_detail",
                slug=product.slug,
            )

    else:

        form = ReviewForm(
            instance=review,
        )

    return render(
        request,
        "reviews/review_form.html",
        {
            "form": form,
            "product": product,
            "review": review,
        },
    )


@login_required
def delete_review(request, review_id):

    review = get_object_or_404(
        Review,
        id=review_id,
        user=request.user,
    )

    slug = review.product.slug

    review.delete()

    return redirect(
        "product_detail",
        slug=slug,
    )
