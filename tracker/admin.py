from django.contrib import admin
from .models import Category, Purchase


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'created_at')
    search_fields = ('name', 'description')


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ('item_name', 'store_name', 'user', 'category', 'price', 'purchase_date', 'warranty_expiry_date')
    list_filter = ('category', 'purchase_date')
    search_fields = ('item_name', 'store_name', 'notes')