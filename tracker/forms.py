from django import forms
from django.core.exceptions import ValidationError
from accounts.models import User
from .models import Category

INPUT_CLASSES = (
    'w-full px-4 py-2.5 rounded-lg border border-slate-300 '
    'focus:outline-none focus:ring-2 focus:ring-indigo-600 focus:border-transparent text-sm'
)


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