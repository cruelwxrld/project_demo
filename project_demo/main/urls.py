from django.urls import path
from . import views

app_name = 'main'

urlpatterns = [
    path('', views.index, name='index'),
    path('login/', views.user_login, name='login'),
    path('guest/', views.guest_login, name='guest'),
    path('logout/', views.user_logout, name='logout'),
    path('product/add/', views.product_add, name='product_add'),
    path('product/edit/<int:product_id>/', views.product_edit, name='product_edit'),
    path('product/delete/<int:product_id>/', views.product_delete, name='product_delete'),
]