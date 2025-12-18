from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.contrib import messages
import json
from products.models import Product
from .models import Cart, CartItem

def get_or_create_cart(request):
    cart_id = request.session.get('cart_id')
    
    if cart_id:
        try:
            cart = Cart.objects.get(id=cart_id)
        except Cart.DoesNotExist:
            cart = Cart.objects.create()
            request.session['cart_id'] = cart.id
    else:
        cart = Cart.objects.create()
        request.session['cart_id'] = cart.id
    
    return cart

def cart_detail(request):
    cart = get_or_create_cart(request)
    cart_items = cart.items.select_related('product').all()

    subtotal = cart.get_total_price() if hasattr(cart, 'get_total_price') else 0

    promo_discount = 0
    promo_code = request.session.get('promo_code')
    if promo_code == 'SUMMER2025':
        promo_discount = subtotal * 0.05
    
    total = subtotal - promo_discount
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
        'subtotal': subtotal,
        'promo_discount': promo_discount,
        'total': total,
        'promo_code': promo_code,
        'item_count': cart.get_total_quantity() if hasattr(cart, 'get_total_quantity') else 0,
    }
    
    return render(request, 'cart/cart.html', context)

@require_POST
def cart_add(request, product_id):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        try:
            cart = get_or_create_cart(request)
            product = get_object_or_404(Product, id=product_id)
  
            if product.stock <= 0:
                return JsonResponse({
                    'success': False,
                    'message': 'Товар отсутствует на складе'
                })
            cart_item, created = CartItem.objects.get_or_create(
                cart=cart,
                product=product,
                defaults={'quantity': 1}
            )
            
            if not created:
                if cart_item.quantity >= product.stock:
                    return JsonResponse({
                        'success': False,
                        'message': f'Доступно только {product.stock} шт. на складе'
                    })
                cart_item.quantity += 1
                cart_item.save()
            response_data = {
                'success': True,
                'message': f'{product.name} добавлен в корзину',
                'cart_count': cart.items.count(),
                'cart_total_quantity': cart.get_total_quantity() if hasattr(cart, 'get_total_quantity') else cart.items.count(),
                'item_quantity': cart_item.quantity,
                'item_total': float(cart_item.get_total_price()),
                'cart_total': float(cart.get_total_price() if hasattr(cart, 'get_total_price') else 0)
            }
            
            return JsonResponse(response_data)
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Ошибка: {str(e)}'
            })
    else:
        cart = get_or_create_cart(request)
        product = get_object_or_404(Product, id=product_id)
        
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': 1}
        )
        
        if not created:
            cart_item.quantity += 1
            cart_item.save()
        
        messages.success(request, f'Товар "{product.name}" добавлен в корзину')
        return redirect('cart:cart_detail')

@require_POST
def cart_update(request, item_id):
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        try:
            data = json.loads(request.body)
            quantity = int(data.get('quantity', 1))
            
            cart = get_or_create_cart(request)
            cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)

            if quantity > cart_item.product.stock:
                return JsonResponse({
                    'success': False,
                    'message': f'Доступно только {cart_item.product.stock} шт.'
                })
            
            if quantity <= 0:

                product_name = cart_item.product.name
                cart_item.delete()
                
                return JsonResponse({
                    'success': True,
                    'message': f'{product_name} удален из корзины',
                    'deleted': True,
                    'cart_count': cart.items.count(),
                    'cart_total': float(cart.get_total_price() if hasattr(cart, 'get_total_price') else 0)
                })

            cart_item.quantity = quantity
            cart_item.save()
            
            return JsonResponse({
                'success': True,
                'message': 'Количество обновлено',
                'quantity': cart_item.quantity,
                'item_total': float(cart_item.get_total_price()),
                'cart_total': float(cart.get_total_price() if hasattr(cart, 'get_total_price') else 0)
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Ошибка: {str(e)}'
            })

@require_POST
def cart_remove(request, item_id):
    cart = get_or_create_cart(request)
    
    try:
        cart_item = CartItem.objects.get(id=item_id, cart=cart)
        product_name = cart_item.product.name
        cart_item.delete()
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': f'{product_name} удален из корзины',
                'cart_count': cart.items.count(),
                'cart_total': float(cart.get_total_price() if hasattr(cart, 'get_total_price') else 0)
            })
        else:
            messages.success(request, f'Товар "{product_name}" удален из корзины')
            
    except CartItem.DoesNotExist:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'message': 'Товар не найден в корзине'
            })
        else:
            messages.error(request, 'Товар не найден в корзине')
    
    return redirect('cart:cart_detail')

@require_POST
def apply_promo(request):
    promo_code = request.POST.get('promo_code', '').strip().upper()

    valid_promos = {
        'SUMMER2025': 0.05,
        'GADGET10': 0.10,
        'WELCOME': 0.15,
    }
    
    if promo_code in valid_promos:
        request.session['promo_code'] = promo_code
        request.session['promo_discount'] = valid_promos[promo_code]
        messages.success(request, f'Промокод "{promo_code}" применен')
    else:
        messages.error(request, 'Неверный промокод')
    
    return redirect('cart:cart_detail')

def remove_promo(request):
    if 'promo_code' in request.session:
        del request.session['promo_code']
    if 'promo_discount' in request.session:
        del request.session['promo_discount']
    
    messages.info(request, 'Промокод удален')
    return redirect('cart:cart_detail')

def cart_clear(request):
    cart = get_or_create_cart(request)
    items_count = cart.items.count()
    cart.items.all().delete()
    
    messages.success(request, f'Корзина очищена ({items_count} товаров удалено)')
    return redirect('cart:cart_detail')

def cart_info(request):
    cart = get_or_create_cart(request)
    
    return JsonResponse({
        'count': cart.items.count(),
        'total_quantity': cart.get_total_quantity() if hasattr(cart, 'get_total_quantity') else cart.items.count(),
        'total_price': float(cart.get_total_price() if hasattr(cart, 'get_total_price') else 0)
    })