from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from accounts.models import User
from .forms import CategoryForm
from .models import Category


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
        category.delete()
        messages.success(request, f'Category "{name}" deleted successfully.')
        return redirect('tracker:category_list')

    return render(request, 'tracker/category_confirm_delete.html', {'category': category})