from django.db import models
from django.urls import reverse

class Category(models.Model):
    name = models.CharField('Название', max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('products:list_by_category', args=[self.slug])

class Product(models.Model):
    category = models.ForeignKey(Category, related_name='products', 
                                on_delete=models.CASCADE, verbose_name='Категория')
    name = models.CharField('Название', max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField('Описание', blank=True)
    price = models.DecimalField('Цена', max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField('Количество')
    available = models.BooleanField('Доступен', default=True)
    image = models.ImageField('Изображение', upload_to='products/%Y/%m/%d/', blank=True)
    created = models.DateTimeField('Создан', auto_now_add=True)
    updated = models.DateTimeField('Обновлен', auto_now=True)
    
    class Meta:
        ordering = ['-created']
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('products:detail', args=[self.id, self.slug])