from django import forms
from django.utils import timezone
from .models import (
    Account,
    Category,
    Transaction,
    RecurringTransaction,
    Budget,
    Forecast
)


class AccountForm(forms.ModelForm):
    """Form for creating and editing accounts"""
    
    class Meta:
        model = Account
        fields = ['name', 'account_type', 'balance', 'is_active']
        widgets = {
            'balance': forms.NumberInput(attrs={'step': '0.01'}),
        }


class CategoryForm(forms.ModelForm):
    """Form for creating and editing categories"""
    
    class Meta:
        model = Category
        fields = ['name', 'category_type', 'icon']


class TransactionForm(forms.ModelForm):
    """Form for creating and editing transactions"""
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if self.user:
            self.fields['account'].queryset = Account.objects.filter(
                user=self.user, is_active=True
            )
            self.fields['category'].queryset = Category.objects.filter(user=self.user)
    
    class Meta:
        model = Transaction
        fields = [
            'account', 'amount', 'transaction_type', 'category',
            'description', 'date', 'is_reconciled', 'notes'
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'amount': forms.NumberInput(attrs={'step': '0.01'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }


class RecurringTransactionForm(forms.ModelForm):
    """Form for creating and editing recurring transactions"""
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if self.user:
            self.fields['account'].queryset = Account.objects.filter(
                user=self.user, is_active=True
            )
            self.fields['category'].queryset = Category.objects.filter(user=self.user)
    
    class Meta:
        model = RecurringTransaction
        fields = [
            'account', 'amount', 'transaction_type', 'category',
            'description', 'frequency', 'start_date', 'end_date',
            'is_active', 'notes'
        ]
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'amount': forms.NumberInput(attrs={'step': '0.01'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }


class BudgetForm(forms.ModelForm):
    """Form for creating and editing budgets"""
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if self.user:
            # Only show expense categories for budgets
            self.fields['category'].queryset = Category.objects.filter(
                user=self.user, category_type='EXPENSE'
            )
    
    def clean(self):
        cleaned_data = super().clean()
        period_start = cleaned_data.get('period_start')
        period_end = cleaned_data.get('period_end')
        
        if period_start and period_end and period_start > period_end:
            raise forms.ValidationError(
                "The start date cannot be after the end date."
            )
        
        return cleaned_data
    
    class Meta:
        model = Budget
        fields = ['category', 'amount', 'period_start', 'period_end']
        widgets = {
            'period_start': forms.DateInput(attrs={'type': 'date'}),
            'period_end': forms.DateInput(attrs={'type': 'date'}),
            'amount': forms.NumberInput(attrs={'step': '0.01'}),
        } 