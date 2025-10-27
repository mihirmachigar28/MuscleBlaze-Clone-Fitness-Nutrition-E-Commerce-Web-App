from .models import cart, saved

def cart_and_saved_count(request):
    if request.user.is_authenticated:
        cart_count = cart.objects.filter(uid=request.user).count()
        saved_count = saved.objects.filter(uid=request.user).count()
    else:
        cart_count = 0
        saved_count = 0
    return {
        'cart_count': cart_count,
        'saved_count': saved_count
    }
