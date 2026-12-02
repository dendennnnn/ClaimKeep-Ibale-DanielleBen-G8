from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from accounts.decorators import role_required
from accounts.models import User
from .forms import CategoryForm, PurchaseForm
from .models import Category, Purchase


def _can_manage_category(user, category):
    if user.role == User.Role.ADMIN:
        return category.user is None
    return category.user == user


@login_required
def category_list_view(request):
    global_categories = Category.objects.filter(user__isnull=True)
    custom_categories = (
        Category.objects.filter(user=request.user)
        if request.user.role == User.Role.CONSUMER
        else Category.objects.none()
    )
    return render(request, 'tracker/category_list.html', {
        'global_categories': global_categories,
        'custom_categories': custom_categories,
    })


@login_required
def category_create_view(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST, user=request.user)
        if form.is_valid():
            with transaction.atomic():
                category = form.save(commit=False)
                category.user = None if request.user.role == User.Role.ADMIN else request.user
                category.save()
            messages.success(request, f'Category "{category.name}" created successfully.')
            return redirect('tracker:category_list')
        messages.error(request, 'Please fix the errors below.')
    else:
        form = CategoryForm(user=request.user)

    return render(request, 'tracker/category_form.html', {
        'form': form,
        'action': 'Create',
    })


@login_required
def category_update_view(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if not _can_manage_category(request.user, category):
        messages.error(request, 'You are not authorized to edit this category.')
        return redirect('tracker:category_list')

    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category, user=request.user)
        if form.is_valid():
            with transaction.atomic():
                form.save()
            messages.success(request, f'Category "{category.name}" updated successfully.')
            return redirect('tracker:category_list')
        messages.error(request, 'Please fix the errors below.')
    else:
        form = CategoryForm(instance=category, user=request.user)

    return render(request, 'tracker/category_form.html', {
        'form': form,
        'action': 'Edit',
        'category': category,
    })


@login_required
def category_delete_view(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if not _can_manage_category(request.user, category):
        messages.error(request, 'You are not authorized to delete this category.')
        return redirect('tracker:category_list')

    if request.method == 'POST':
        name = category.name
        with transaction.atomic():
            category.delete()
        messages.success(request, f'Category "{name}" deleted successfully.')
        return redirect('tracker:category_list')

    return render(request, 'tracker/category_confirm_delete.html', {'category': category})


@role_required([User.Role.CONSUMER])
def purchase_list_view(request):
    purchases = Purchase.objects.filter(user=request.user).select_related('category')
    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '').strip()
    status_filter = request.GET.get('status', '').strip()

    if query:
        purchases = purchases.filter(
            Q(item_name__icontains=query) | Q(store_name__icontains=query)
        )
    if category_id.isdigit():
        purchases = purchases.filter(category_id=int(category_id))
    else:
        category_id = ''

    purchase_list = list(purchases)
    if status_filter:
        purchase_list = [p for p in purchase_list if p.warranty_status == status_filter]

    categories = Category.objects.filter(Q(user__isnull=True) | Q(user=request.user))

    return render(request, 'tracker/purchase_list.html', {
        'purchases': purchase_list,
        'categories': categories,
        'query': query,
        'selected_category': category_id,
        'selected_status': status_filter,
    })


@role_required([User.Role.CONSUMER])
def purchase_detail_view(request, pk):
    purchase = get_object_or_404(
        Purchase.objects.select_related('category'),
        pk=pk,
        user=request.user,
    )
    return render(request, 'tracker/purchase_detail.html', {'purchase': purchase})


@role_required([User.Role.CONSUMER])
def purchase_create_view(request):
    if request.method == 'POST':
        form = PurchaseForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            with transaction.atomic():
                purchase = form.save(commit=False)
                purchase.user = request.user
                purchase.save()
            messages.success(request, f'Purchase "{purchase.item_name}" logged successfully.')
            return redirect('tracker:purchase_list')
        messages.error(request, 'Please fix the errors below.')
    else:
        form = PurchaseForm(user=request.user)

    return render(request, 'tracker/purchase_form.html', {
        'form': form,
        'action': 'Log',
    })


@role_required([User.Role.CONSUMER])
def purchase_update_view(request, pk):
    purchase = get_object_or_404(Purchase, pk=pk, user=request.user)
    if request.method == 'POST':
        form = PurchaseForm(request.POST, request.FILES, instance=purchase, user=request.user)
        if form.is_valid():
            with transaction.atomic():
                form.save()
            messages.success(request, f'Purchase "{purchase.item_name}" updated successfully.')
            return redirect('tracker:purchase_detail', pk=purchase.pk)
        messages.error(request, 'Please fix the errors below.')
    else:
        form = PurchaseForm(instance=purchase, user=request.user)

    return render(request, 'tracker/purchase_form.html', {
        'form': form,
        'action': 'Edit',
        'purchase': purchase,
    })


@role_required([User.Role.CONSUMER])
def purchase_delete_view(request, pk):
    purchase = get_object_or_404(Purchase, pk=pk, user=request.user)
    if request.method == 'POST':
        name = purchase.item_name
        with transaction.atomic():
            purchase.delete()
        messages.success(request, f'Purchase "{name}" deleted successfully.')
        return redirect('tracker:purchase_list')

    return render(request, 'tracker/purchase_confirm_delete.html', {'purchase': purchase})


@role_required([User.Role.CONSUMER])
def purchase_receipt_download_view(request, pk):
    purchase = get_object_or_404(Purchase, pk=pk, user=request.user)
    if not purchase.receipt_file:
        raise Http404('No receipt file attached to this purchase.')
    try:
        return FileResponse(purchase.receipt_file.open('rb'), as_attachment=False)
    except FileNotFoundError:
        raise Http404('Receipt file could not be found.')