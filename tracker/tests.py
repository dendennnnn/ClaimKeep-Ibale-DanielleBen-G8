from datetime import date, timedelta
from decimal import Decimal
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from accounts.models import User
from .models import Category, Purchase


def _create_user(email, password, role, full_name='Test User'):
    field_names = {f.name for f in User._meta.get_fields()}
    kwargs = {'email': email, 'password': password, 'role': role}
    if 'full_name' in field_names:
        kwargs['full_name'] = full_name
    if 'username' in field_names:
        kwargs['username'] = email
    return User.objects.create_user(**kwargs)


class TrackerHardeningTests(TestCase):
    def setUp(self):
        self.consumer = _create_user(
            'consumer1@test.com',
            'TestPass123!',
            User.Role.CONSUMER,
            'Consumer One',
        )
        self.other_consumer = _create_user(
            'consumer2@test.com',
            'TestPass123!',
            User.Role.CONSUMER,
            'Consumer Two',
        )
        self.admin = _create_user(
            'admin@test.com',
            'TestPass123!',
            User.Role.ADMIN,
            'Admin User',
        )
        self.global_category = Category.objects.create(
            name='Electronics',
            description='Default electronics category',
            user=None,
        )
        self.purchase = Purchase.objects.create(
            user=self.consumer,
            category=self.global_category,
            item_name='Laptop HP',
            store_name='GigaHertz',
            purchase_date=date(2026, 10, 13),
            price=Decimal('49000.00'),
            warranty_expiry_date=date(2028, 10, 13),
        )

    def test_purchase_list_requires_login(self):
        response = self.client.get(reverse('tracker:purchase_list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('accounts:login'), response.url)

    def test_create_purchase_valid_input(self):
        self.client.force_login(self.consumer)
        response = self.client.post(reverse('tracker:purchase_create'), {
            'item_name': 'Sony Headphones',
            'store_name': 'Power Mac Center',
            'category': self.global_category.pk,
            'purchase_date': '2026-11-01',
            'price': '15990.00',
            'warranty_expiry_date': '2027-11-01',
            'notes': '1 year store warranty',
        })
        self.assertRedirects(response, reverse('tracker:purchase_list'))
        self.assertTrue(
            Purchase.objects.filter(user=self.consumer, item_name='Sony Headphones').exists()
        )

    def test_create_purchase_invalid_warranty_date(self):
        self.client.force_login(self.consumer)
        response = self.client.post(reverse('tracker:purchase_create'), {
            'item_name': 'iPhone 15 Pro',
            'store_name': 'iMac Store',
            'category': self.global_category.pk,
            'purchase_date': '2026-11-20',
            'price': '39590.00',
            'warranty_expiry_date': '2026-11-11',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'Warranty expiry date cannot be earlier than the purchase date.',
        )
        self.assertFalse(Purchase.objects.filter(item_name='iPhone 15 Pro').exists())

    def test_create_purchase_negative_price_rejected(self):
        self.client.force_login(self.consumer)
        response = self.client.post(reverse('tracker:purchase_create'), {
            'item_name': 'Broken Item',
            'store_name': 'Test Store',
            'purchase_date': '2026-11-20',
            'price': '-100.00',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Purchase.objects.filter(item_name='Broken Item').exists())

    def test_create_purchase_invalid_receipt_extension_rejected(self):
        self.client.force_login(self.consumer)
        bad_file = SimpleUploadedFile('malware.exe', b'MZ...', content_type='application/octet-stream')
        response = self.client.post(reverse('tracker:purchase_create'), {
            'item_name': 'Monitor',
            'store_name': 'Tech Hub',
            'purchase_date': '2026-11-20',
            'price': '12000.00',
            'receipt_file': bad_file,
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'Only JPG, PNG, WEBP, and PDF receipt files are allowed.',
        )

    def test_cannot_view_other_users_purchase(self):
        self.client.force_login(self.other_consumer)
        response = self.client.get(reverse('tracker:purchase_detail', args=[self.purchase.pk]))
        self.assertEqual(response.status_code, 404)

    def test_cannot_edit_other_users_purchase(self):
        self.client.force_login(self.other_consumer)
        response = self.client.post(reverse('tracker:purchase_update', args=[self.purchase.pk]), {
            'item_name': 'Hacked Item',
            'store_name': 'Hacked Store',
            'purchase_date': '2026-10-13',
            'price': '1.00',
        })
        self.assertEqual(response.status_code, 404)
        self.purchase.refresh_from_db()
        self.assertEqual(self.purchase.item_name, 'Laptop HP')

    def test_cannot_delete_other_users_purchase(self):
        self.client.force_login(self.other_consumer)
        response = self.client.post(reverse('tracker:purchase_delete', args=[self.purchase.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Purchase.objects.filter(pk=self.purchase.pk).exists())

    def test_admin_blocked_from_consumer_purchase_list(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse('tracker:purchase_list'))
        self.assertNotEqual(response.status_code, 200)

    def test_duplicate_category_name_rejected(self):
        self.client.force_login(self.consumer)
        response = self.client.post(reverse('tracker:category_create'), {
            'name': 'electronics',
            'description': 'Duplicate of global category',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'You already have access to a category with this name.',
        )