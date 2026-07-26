from django.urls import path

from .views import (
    register_view,
    UserLoginView,
    logout_view,
    profile_view,
    edit_profile_view,
)

urlpatterns = [

    path(
        "register/",
        register_view,
        name="register",
    ),

    path(
        "login/",
        UserLoginView.as_view(),
        name="login",
    ),

    path(
        "logout/",
        logout_view,
        name="logout",
    ),

    path(
        "profile/",
        profile_view,
        name="profile",
    ),

    path(
        "profile/edit/",
        edit_profile_view,
        name="edit_profile",
    ),

]