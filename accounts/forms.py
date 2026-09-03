from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

from .models import CustomUser
from .models import Address
from django.contrib.auth.forms import PasswordChangeForm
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

class AddressForm(forms.ModelForm):

    class Meta:
        model = Address

        fields = [
            "full_name",
            "phone",
            "address",
            "city",
            "state",
            "pincode",
            "is_default",
        ]

        widgets = {

            "full_name": forms.TextInput(attrs={
                "class":"form-control"
            }),

            "phone": forms.TextInput(attrs={
                "class":"form-control"
            }),

            "address": forms.Textarea(attrs={
                "class":"form-control",
                "rows":4,
            }),

            "city": forms.TextInput(attrs={
                "class":"form-control"
            }),

            "state": forms.TextInput(attrs={
                "class":"form-control"
            }),

            "pincode": forms.TextInput(attrs={
                "class":"form-control"
            }),

            "is_default": forms.CheckboxInput(attrs={
                "class":"form-check-input"
            }),
        }
        
class CustomPasswordChangeForm(PasswordChangeForm):

    class Meta:
        fields = (
            "old_password",
            "new_password1",
            "new_password2",
        )