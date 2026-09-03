from django.urls import path
from . import views

urlpatterns = [
    # ===========================
    # Dashboard
    # ===========================
    path(
        "",
        views.dashboard,
        name="admin_dashboard",
    ),
    # ===========================
    # Orders
    # ===========================
    path(
        "orders/",
        views.order_list,
        name="admin_orders",
    ),
    path(
        "orders/<int:id>/",
        views.order_detail,
        name="admin_order_detail",
    ),
    path(
        "orders/<int:id>/update/",
        views.update_order_status,
        name="update_order_status",
    ),
    # ===========================
    # Return Requests
    # ===========================
    path(
        "returns/",
        views.return_requests,
        name="admin_returns",
    ),
    path(
        "returns/<int:id>/",
        views.return_detail,
        name="admin_return_detail",
    ),
    path(
        "returns/<int:id>/update/",
        views.update_return_status,
        name="update_return_status",
    ),
    path(
        "orders/<int:id>/approve-return/",
        views.approve_return,
        name="approve_return",
    ),
    path(
        "orders/<int:id>/reject-return/",
        views.reject_return,
        name="reject_return",
    ),
    path(
        "admin/returns/",
        views.return_requests,
        name="return_requests",
    ),
    path(
        "admin/returns/<int:order_id>/",
        views.update_return_status,
        name="update_return_status",
    ),
]
