from datetime import timedelta
from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='categories',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'categories'
        ordering = ['name']

    @property
    def is_global(self):
        return self.user is None

    def __str__(self):
        return self.name


class Purchase(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='purchases',
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='purchases',
    )
    item_name = models.CharField(max_length=150)
    store_name = models.CharField(max_length=150)
    purchase_date = models.DateField()
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
    )
    warranty_expiry_date = models.DateField(null=True, blank=True)
    receipt_file = models.FileField(upload_to='receipts/', null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'purchases'
        ordering = ['-purchase_date', '-created_at']

    @property
    def warranty_status(self):
        if not self.warranty_expiry_date:
            return 'No Warranty'
        today = timezone.localdate()
        if self.warranty_expiry_date < today:
            return 'Expired'
        if self.warranty_expiry_date <= today + timedelta(days=30):
            return 'Expiring Soon'
        return 'Active'

    @property
    def days_remaining(self):
        if not self.warranty_expiry_date:
            return None
        return (self.warranty_expiry_date - timezone.localdate()).days

    def __str__(self):
        return f'{self.item_name} ({self.store_name})'