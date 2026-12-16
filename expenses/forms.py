
from django import forms
from .models import Expense


class ExpenseForm(forms.ModelForm):

    class Meta:
        model = Expense

        fields = [
            'title',
            'amount',
            'category',
            'date',
            'notes'
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Enter expense name'
            }),

            'amount': forms.NumberInput(attrs={
                'class': 'form-input',
                'placeholder': 'Enter amount',
                'min': '0.01',
                'step': '0.01'
            }),

            'category': forms.Select(attrs={
                'class': 'form-input'
            }),

            'date': forms.DateInput(attrs={
                'class': 'form-input',
                'type': 'date'
            }),

            'notes': forms.Textarea(attrs={
                'class': 'form-input',
                'placeholder': 'Additional notes',
                'rows': 3
            }),
        }
