from rest_framework import serializers

from products.models import Product, Category

from reviews.models import Review


class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category

        fields = [
            "id",
            "name",
            "slug",
            "image",
            "description",
        ]


class ProductSerializer(serializers.ModelSerializer):

    category = CategorySerializer(read_only=True)

    average_rating = serializers.ReadOnlyField()
    review_count = serializers.ReadOnlyField()

    class Meta:
        model = Product

        fields = [
            "id",
            "name",
            "slug",
            "short_description",
            "description",
            "manufacturer",
            "sku",
            "image",
            "price",
            "discount_price",
            "stock",
            "weight",
            "package_size",
            "packaged_date",
            "expiry_date",
            "is_available",
            "is_featured",
            "average_rating",
            "review_count",
            "category",
            "created_at",
            "updated_at",
        ]
        
class ReviewSerializer(serializers.ModelSerializer):

    user_name = serializers.CharField(
        source="user.username",
        read_only=True,
    )

    class Meta:
        model = Review

        fields = [
            "id",
            "user_name",
            "rating",
            "comment",
            "created_at",
            "updated_at",
        ]