from django.urls import path
from . import views


urlpatterns = [
    path('', views.transactions_view, name='transactions_view'),
]