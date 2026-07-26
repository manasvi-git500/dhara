from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

from .models import CustomUser


class UserRegistrationForm(UserCreationForm):

    class Meta:
        model = CustomUser

        fields = (
            "first_name",
            "last_name",
            "username",
            "email",
            "phone",
            "profile_image",
            "password1",
            "password2",
        )


class UserLoginForm(AuthenticationForm):

    username = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "placeholder": "Username",
                "class": "form-control",
            }
        )
    )

    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Password",
                "class": "form-control",
            }
        )
    )


class UserUpdateForm(forms.ModelForm):

    class Meta:
        model = CustomUser

        fields = (
            "first_name",
            "last_name",
            "email",
            "phone",
            "profile_image",
            "date_of_birth",
        )