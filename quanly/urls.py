from django.urls import path
from . import views

app_name = 'quanly'

urlpatterns = [
    path('get_customer_info/', views.get_customer_info, name='get_customer_info'),
    path('get_lieu_trinh_price/', views.get_lieu_trinh_price, name='get_lieu_trinh_price'),
]