import os
from django import forms
from django.core.exceptions import ValidationError
from django.db.models import Q
from accounts.models import User
from .models import Category, Purchase

INPUT_CLASSES = (
    'w-full px-4 py-2.5 rounded-lg border border-slate-300 '
    'focus:outline-none focus:ring-2 focus:ring-indigo-600 focus:border-transparent text-sm'
)

ALLOWED_RECEIPT_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.pdf'}
MAX_RECEIPT_SIZE_BYTES = 5 * 1024 * 1024


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ('name', 'description')
        widgets = {
            'name': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'e.g., Electronics, Home Appliances',
            }),
            'description': forms.Textarea(attrs={
                'class': INPUT_CLASSES,
                'rows': 3,
                'placeholder': 'Optional short description for this category',
            }),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

    def clean_name(self):
        name = self.cleaned_data.get('name', '').strip()
        if not name:
            raise ValidationError('Category name is required.')

        qs = Category.objects.filter(name__iexact=name)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)

        if self.user and self.user.role == User.Role.ADMIN:
            if qs.filter(user__isnull=True).exists():
                raise ValidationError('A global category with this name already exists.')
        else:
            if qs.filter(user__isnull=True).exists() or qs.filter(user=self.user).exists():
                raise ValidationError('You already have access to a category with this name.')

        return name


class PurchaseForm(forms.ModelForm):
    class Meta:
        model = Purchase
        fields = (
            'item_name',
            'store_name',
            'category',
            'purchase_date',
            'price',
            'warranty_expiry_date',
            'receipt_file',
            'notes',
        )
        widgets = {
            'item_name': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'e.g., Sony WH-1000XM5 Headphones',
            }),
            'store_name': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'e.g., Power Mac Center, Shopee Mall',
            }),
            'category': forms.Select(attrs={'class': INPUT_CLASSES}),
            'purchase_date': forms.DateInput(attrs={'class': INPUT_CLASSES, 'type': 'date'}),
            'price': forms.NumberInput(attrs={
                'class': INPUT_CLASSES,
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00',
            }),
            'warranty_expiry_date': forms.DateInput(attrs={'class': INPUT_CLASSES, 'type': 'date'}),
            'receipt_file': forms.ClearableFileInput(attrs={
                'class': INPUT_CLASSES,
                'accept': '.jpg,.jpeg,.png,.webp,.pdf',
            }),
            'notes': forms.Textarea(attrs={
                'class': INPUT_CLASSES,
                'rows': 3,
                'placeholder': 'Serial number, warranty terms, or other notes',
            }),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['category'].queryset = Category.objects.filter(
                Q(user__isnull=True) | Q(user=user)
            )
        self.fields['category'].empty_label = 'Select a category (optional)'

    def clean_item_name(self):
        item_name = self.cleaned_data.get('item_name', '').strip()
        if not item_name:
            raise ValidationError('Item name is required.')
        return item_name

    def clean_store_name(self):
        store_name = self.cleaned_data.get('store_name', '').strip()
        if not store_name:
            raise ValidationError('Store name is required.')
        return store_name

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is not None and price < 0:
            raise ValidationError('Price cannot be negative.')
        return price

    def clean_receipt_file(self):
        receipt = self.cleaned_data.get('receipt_file')
        if not receipt:
            return receipt

        ext = os.path.splitext(receipt.name)[1].lower()
        if ext not in ALLOWED_RECEIPT_EXTENSIONS:
            raise ValidationError('Only JPG, PNG, WEBP, and PDF receipt files are allowed.')

        if receipt.size > MAX_RECEIPT_SIZE_BYTES:
            raise ValidationError('Receipt file size must not exceed 5 MB.')

        return receipt

    def clean(self):
        cleaned_data = super().clean()
        purchase_date = cleaned_data.get('purchase_date')
        warranty_expiry_date = cleaned_data.get('warranty_expiry_date')
        if purchase_date and warranty_expiry_date and warranty_expiry_date < purchase_date:
            self.add_error('warranty_expiry_date', 'Warranty expiry date cannot be earlier than the purchase date.')
        return cleaned_data