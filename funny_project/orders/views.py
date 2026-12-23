from django.shortcuts import render, redirect
from cart.cart import Cart
from .models import Order, OrderItem


def order_create(request):
    cart = Cart(request)
    if request.method == 'POST':
        if len(cart) == 0:
            return redirect('cart:cart_detail')

        delivery_method = request.POST.get('delivery_method', 'nova-poshta')
        city = (request.POST.get('city') or '').strip()
        address = (request.POST.get('address') or '').strip()

        if delivery_method == 'pickup':
            city = city or 'с. Миколаївка (Одеська обл.)'
            address = address or 'Самовивіз з пасіки (вул. Дністровська, 115)'

        # Створюємо замовлення на основі даних з форми у кошику
        order = Order.objects.create(
            first_name=request.POST.get('first_name', '').strip(),
            last_name=request.POST.get('last_name', '').strip(),
            phone=request.POST.get('phone', '').strip(),
            email=(request.POST.get('email') or '').strip(),
            city=city,
            address=address,
            delivery_method=delivery_method,
            payment_method=request.POST.get('payment_method', 'card'),
            comment=(request.POST.get('comment') or '').strip(),
            user=request.user if request.user.is_authenticated else None,
        )

        # Переносимо товари з сесії кошика в моделі OrderItem
        for item in cart:
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                price=item['price'],
                quantity=item['quantity'],
            )

        # Очищуємо сесію кошика після успішного замовлення
        cart.clear()

        context = {
            'order': order,
        }
        return render(request, 'order_success.html', context)

    return redirect('cart:cart_detail')