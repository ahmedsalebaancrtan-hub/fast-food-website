from django.contrib import admin
from .models import Category, MenuItem
from .models import CartItem, Order, OrderItem
from .models import NewsletterSubscriber

admin.site.register(Category)
admin.site.register(MenuItem)
admin.site.register(CartItem)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(NewsletterSubscriber)
