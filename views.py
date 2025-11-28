from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import MenuItem, CartItem, Category, Order, OrderItem, NewsletterSubscriber
from .forms import NewsletterForm
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm






def home(request):
    category_id = request.GET.get('category')
    categories = Category.objects.all()

    # Newsletter form handling
    if request.method == 'POST':
        form = NewsletterForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            NewsletterSubscriber.objects.get_or_create(email=email)
            messages.success(request, "Thanks for subscribing!")
            return redirect('home')
    else:
        form = NewsletterForm()

    items = MenuItem.objects.filter(category__id=category_id) if category_id else MenuItem.objects.all()

    return render(request, 'restaurant/home.html', {
        'categories': categories,
        'items': items,
        'active_category': int(category_id) if category_id else None,
        'form': form
    })


@login_required
def add_to_cart(request, item_id):
    item = get_object_or_404(MenuItem, id=item_id)
    cart_item, created = CartItem.objects.get_or_create(user=request.user, item=item)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return redirect('view_cart')


@login_required
def view_cart(request):
    cart_items = CartItem.objects.filter(user=request.user)
    total_price = sum(item.get_total_price() for item in cart_items)
    return render(request, 'restaurant/cart.html', {
        'cart_items': cart_items,
        'total_price': total_price
    })


@login_required
def remove_from_cart(request, item_id):
    cart_item = CartItem.objects.filter(user=request.user, item__id=item_id).first()
    if cart_item:
        cart_item.delete()
    return redirect('view_cart')


@login_required
def increase_quantity(request, item_id):
    cart_item = CartItem.objects.filter(user=request.user, item__id=item_id).first()
    if cart_item:
        cart_item.quantity += 1
        cart_item.save()
    return redirect('view_cart')


@login_required
def decrease_quantity(request, item_id):
    cart_item = CartItem.objects.filter(user=request.user, item__id=item_id).first()
    if cart_item:
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()
    return redirect('view_cart')


@login_required
def checkout(request):
    cart_items = CartItem.objects.filter(user=request.user)
    if not cart_items.exists():
        return redirect('view_cart')

    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        payment = request.POST.get('payment_method')

        order = Order.objects.create(
            user=request.user,
            name=name,
            phone=phone,
            address=address,
            payment_method=payment
        )

        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                item=cart_item.item,
                quantity=cart_item.quantity
            )

        cart_items.delete()

        messages.success(request, "Order placed successfully!")
        return redirect('order_success', order_id=order.id)

    return render(request, 'restaurant/checkout.html')


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order_items = OrderItem.objects.filter(order=order)
    total = sum(item.item.price * item.quantity for item in order_items)

    return render(request, 'restaurant/order_success.html', {
        'order': order,
        'order_items': order_items,
        'order_total': total
    })


