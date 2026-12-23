from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from catalog.models import Product
from .cart import Cart


def _is_ajax(request):
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'


def _cart_payload(cart, extra=None):
    payload = {
        'ok': True,
        'cart_items_count': len(cart),
        'cart_total_price': round(cart.get_total_price(), 2),
    }
    if extra:
        payload.update(extra)
    return payload


@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    quantity = max(1, int(request.POST.get('quantity', 1)))
    cart.add(product=product, quantity=quantity)

    if _is_ajax(request):
        return JsonResponse(_cart_payload(cart, {
            'product_id': product.id,
            'product_name': product.name,
            'quantity_added': quantity,
        }))

    return redirect('cart:cart_detail')


@require_POST
def cart_update(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get('quantity', 1))

    product_key = str(product.id)
    if quantity <= 0:
        cart.remove(product)
        item_quantity = 0
        item_total_price = 0
        removed = True
    else:
        cart.add(product=product, quantity=quantity, update_quantity=True)
        item_quantity = cart.cart.get(product_key, {}).get('quantity', 0)
        price = float(cart.cart.get(product_key, {}).get('price', product.price))
        item_total_price = round(price * item_quantity, 2)
        removed = False

    if _is_ajax(request):
        return JsonResponse(_cart_payload(cart, {
            'product_id': product.id,
            'quantity': item_quantity,
            'item_total_price': item_total_price,
            'removed': removed,
        }))

    return redirect('cart:cart_detail')


def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)

    if _is_ajax(request):
        return JsonResponse(_cart_payload(cart, {
            'product_id': product.id,
            'removed': True,
        }))

    return redirect('cart:cart_detail')


def cart_detail(request):
    cart = Cart(request)
    context = {
        'cart': cart,
    }
    return render(request, 'cart.html', context)
