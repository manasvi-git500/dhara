from .models import Cart


def get_or_create_cart(user):
    """
    Returns the user's cart.
    Creates one if it doesn't exist.
    """

    cart, created = Cart.objects.get_or_create(
        user=user
    )

    return cart