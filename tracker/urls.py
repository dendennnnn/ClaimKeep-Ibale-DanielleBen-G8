from django.urls import path
from . import views

app_name = 'tracker'

urlpatterns = [
    path('categories/', views.category_list_view, name='category_list'),
    path('categories/add/', views.category_create_view, name='category_create'),
    path('categories/<int:pk>/edit/', views.category_update_view, name='category_update'),
    path('categories/<int:pk>/delete/', views.category_delete_view, name='category_delete'),
    path('purchases/', views.purchase_list_view, name='purchase_list'),
    path('purchases/add/', views.purchase_create_view, name='purchase_create'),
    path('purchases/<int:pk>/', views.purchase_detail_view, name='purchase_detail'),
    path('purchases/<int:pk>/edit/', views.purchase_update_view, name='purchase_update'),
    path('purchases/<int:pk>/delete/', views.purchase_delete_view, name='purchase_delete'),
    path('purchases/<int:pk>/receipt/', views.purchase_receipt_download_view, name='purchase_receipt'),
]