from .models import Cart

def cart(request):
    cart_items_count = 0
    if 'cart_id' in request.session:
        cart_id = request.session['cart_id']
        try:
            cart = Cart.objects.get(id=cart_id)
            cart_items_count = cart.items.count()
        except Cart.DoesNotExist:
            pass
    return {'cart_items_count': cart_items_count}