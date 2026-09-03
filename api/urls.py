from django.urls import path

from . import views

urlpatterns = [
    path(
        "products/",
        views.product_list,
        name="api_product_list",
    ),
    path(
        "products/<slug:slug>/",
        views.product_detail,
        name="api_product_detail",
    ),
    path(
        "products/<slug:slug>/reviews/",
        views.product_reviews,
        name="api_product_reviews",
    ),
    path(
        "categories/",
        views.category_list,
        name="api_category_list",
    ),
]
