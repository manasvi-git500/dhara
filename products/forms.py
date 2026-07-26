from django import forms

from .models import Category, Product


class CategoryForm(forms.ModelForm):

    class Meta:

        model = Category

        fields = [
            "name",
            "image",
            "description",
            "is_active",
        ]


class ProductForm(forms.ModelForm):

    class Meta:

        model = Product

        fields = [

            "category",

            "name",

            "short_description",

            "description",

            "manufacturer",

            "sku",

            "image",

            "price",

            "discount_price",

            "stock",

            "weight",

            "is_available",

            "is_featured",

        ]

        widgets = {

            "description": forms.Textarea(
                attrs={
                    "rows": 5,
                }
            ),

            "short_description": forms.TextInput(
                attrs={
                    "maxlength": 250,
                }
            ),

        }