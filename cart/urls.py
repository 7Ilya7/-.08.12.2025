from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('', views.cart_detail, name='cart_detail'),
    path('add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('update/<int:item_id>/', views.cart_update, name='cart_update'),
    path('remove/<int:item_id>/', views.cart_remove, name='cart_remove'),
    path('clear/', views.cart_clear, name='cart_clear'),
    path('apply-promo/', views.apply_promo, name='apply_promo'),
    path('remove-promo/', views.remove_promo, name='remove_promo'),
    path('info/', views.cart_info, name='cart_info'),
]