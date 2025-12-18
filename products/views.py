from django.shortcuts import render, get_object_or_404
from .models import Product, Category
from django.db.models import Q

def catalog(request):
    products = Product.objects.filter(available=True)
    categories = Category.objects.all()

    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)

    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)
    
    context = {
        'products': products,
        'categories': categories,
    }
    return render(request, 'products/catalog.html', context)

def product_detail(request, id, slug):
    product = get_object_or_404(Product, id=id, slug=slug, available=True)
    context = {
        'product': product,
    }
    return render(request, 'products/product_detail.html', context)