from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator


class Account(models.Model):
    """Account model for tracking different financial accounts (checking, savings, credit cards)"""
    ACCOUNT_TYPES = [
        ('CHECKING', 'Checking Account'),
        ('SAVINGS', 'Savings Account'),
        ('CREDIT', 'Credit Card'),
        ('INVESTMENT', 'Investment'),
        ('OTHER', 'Other'),
    ]
    
    name = models.CharField(max_length=100)
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPES)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='accounts')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.get_account_type_display()})"
    
    class Meta:
        ordering = ['name']


class Category(models.Model):
    """Categories for transactions (e.g., Groceries, Utilities, Salary)"""
    CATEGORY_TYPES = [
        ('INCOME', 'Income'),
        ('EXPENSE', 'Expense'),
        ('TRANSFER', 'Transfer'),
        ('INVESTMENT', 'Investment'),
    ]
    
    name = models.CharField(max_length=100)
    category_type = models.CharField(max_length=20, choices=CATEGORY_TYPES)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='categories')
    icon = models.CharField(max_length=50, blank=True, null=True)  # For UI display
    
    def __str__(self):
        return f"{self.name} ({self.get_category_type_display()})"
    
    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']


class Transaction(models.Model):
    """Model for all financial transactions"""
    TRANSACTION_TYPES = [
        ('INCOME', 'Income'),
        ('EXPENSE', 'Expense'),
        ('TRANSFER', 'Transfer'),
    ]
    
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='transactions'
    )
    description = models.CharField(max_length=255)
    date = models.DateField(default=timezone.now)
    is_reconciled = models.BooleanField(default=False)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.date}: {self.description} - {self.amount}"
    
    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        # Update account balance
        if is_new:
            account = self.account
            if self.transaction_type == 'INCOME':
                account.balance += self.amount
            elif self.transaction_type == 'EXPENSE':
                account.balance -= self.amount
            account.save()
    
    class Meta:
        ordering = ['-date', '-created_at']


class RecurringTransaction(models.Model):
    """Model for scheduled recurring transactions like salary, bills, etc."""
    FREQUENCY_CHOICES = [
        ('DAILY', 'Daily'),
        ('WEEKLY', 'Weekly'),
        ('BIWEEKLY', 'Bi-weekly'),
        ('MONTHLY', 'Monthly'),
        ('QUARTERLY', 'Quarterly'),
        ('ANNUALLY', 'Annually'),
    ]
    
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='recurring_transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0.01)])
    transaction_type = models.CharField(max_length=20, choices=Transaction.TRANSACTION_TYPES)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='recurring_transactions'
    )
    description = models.CharField(max_length=255)
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES)
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    last_generated = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.description} ({self.frequency}: {self.amount})"
    
    class Meta:
        ordering = ['-start_date']


class Budget(models.Model):
    """Budget model for setting spending limits by category"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='budgets')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='budgets')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    period_start = models.DateField()
    period_end = models.DateField()
    
    def __str__(self):
        return f"{self.category.name} Budget: {self.amount}"
    
    class Meta:
        ordering = ['period_start', 'category']


class Forecast(models.Model):
    """Financial forecasts based on transaction history"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='forecasts')
    date = models.DateField()
    projected_balance = models.DecimalField(max_digits=12, decimal_places=2)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Forecast for {self.date}: {self.projected_balance}"
    
    class Meta:
        ordering = ['date']
