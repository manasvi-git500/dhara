from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "",
        include("core.urls"),
    ),
    path(
        "accounts/",
        include("accounts.urls"),
    ),
    path("cart/", include("cart.urls")),
    path("shop/", include("products.urls")),
    path("wishlist/", include("wishlist.urls")),
    path("", include("orders.urls")),
    path("reviews/", include("reviews.urls")),
    path(
        "api/",
        include("api.urls"),
    ),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )
