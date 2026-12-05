from django.urls import path
from . import views

urlpatterns = [
    path('', views.products, name='products'),
    path('product_create/', views.product_create, name='product_create'),

]