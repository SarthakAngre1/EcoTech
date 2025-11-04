from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from .models import Cart, CartItem

@receiver(user_logged_in)
def merge_carts_on_login(sender, request, user, **kwargs):
    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        session_key = request.session.session_key

    try:
        session_cart = Cart.objects.get(session_key=session_key, user=None)
    except Cart.DoesNotExist:
        return  # No guest cart to merge

    # Get or create the user's cart
    user_cart, created = Cart.objects.get_or_create(user=user, defaults={"session_key": session_key})

    # Merge items
    for item in session_cart.items.all():
        existing_item, created = CartItem.objects.get_or_create(cart=user_cart, product=item.product)
        if not created:
            existing_item.quantity += item.quantity
        existing_item.save()

    session_cart.delete()
    user_cart.session_key = session_key
    user_cart.save()
