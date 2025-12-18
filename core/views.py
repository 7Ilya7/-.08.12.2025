from django.shortcuts import render
from products.models import Product

def home(request):
    new_products = Product.objects.filter(available=True).order_by('-created')[:8]
    context = {
        'new_products': new_products,
    }
    return render(request, 'core/home.html', context)

def contacts(request):
    return render(request, 'core/contacts.html')