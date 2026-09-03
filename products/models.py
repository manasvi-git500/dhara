from django.db import models
from django.utils.text import slugify
from django.db.models import Avg

class Category(models.Model):

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True)

    image = models.ImageField(
        upload_to="categories/",
        blank=True,
        null=True
    )

    description = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="products"
    )

    name = models.CharField(max_length=200)

    slug = models.SlugField(unique=True, blank=True)

    short_description = models.CharField(max_length=250)

    description = models.TextField()

    manufacturer = models.CharField(
        max_length=150,
        default="Godavari Biotech"
    )

    sku = models.CharField(max_length=50, unique=True)

    image = models.ImageField(
        upload_to="products/",
        blank=True,
        null=True
    )

    price = models.DecimalField(max_digits=10, decimal_places=2)

    discount_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )

    stock = models.PositiveIntegerField(default=0)

    weight = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        help_text="Weight in kg"
    )

    package_size = models.CharField(
        max_length=100,
        default="1 Litre"
    )
    
    packaged_date = models.DateField(
        blank=True,
        null=True,
    )
    
    expiry_date = models.DateField(
        blank=True,
        null=True,
    )
    
    is_available = models.BooleanField(default=True)

    is_featured = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)
    
    @property
    def average_rating(self):
    
        avg = self.reviews.filter(
            is_approved=True
        ).aggregate(
            Avg("rating")
        )["rating__avg"]
    
        return round(avg,1) if avg else 0

    @property
    def review_count(self):
    
        return self.reviews.filter(
            is_approved=True
        ).count()

    class Meta:
        verbose_name = "Product"
        verbose_name_plural = "Products"
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):

        if not self.slug:
            self.slug = slugify(self.name)

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ProductImage(models.Model):

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="images"
    )

    class Meta:
        ordering = ["-is_primary", "id"]

    image = models.ImageField(upload_to="products/")

    is_primary = models.BooleanField(default=False)

    def __str__(self):
        return self.product.name