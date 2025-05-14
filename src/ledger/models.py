from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.validators import MinValueValidator
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

User = get_user_model()


class Account(models.Model):
    """Account model for tracking different financial accounts (checking, savings, credit cards)"""

    ACCOUNT_TYPES = [
        ("CHECKING", "Checking Account"),
        ("SAVINGS", "Savings Account"),
        ("CREDIT", "Credit Card"),
        ("INVESTMENT", "Investment"),
        ("OTHER", "Other"),
    ]

    name = models.CharField(max_length=100)
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPES)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="accounts")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.get_account_type_display()})"

    class Meta:
        ordering = ["name"]


class Category(models.Model):
    """Categories for transactions (e.g., Groceries, Utilities, Salary)"""

    CATEGORY_TYPES = [
        ("INCOME", "Income"),
        ("EXPENSE", "Expense"),
        ("TRANSFER", "Transfer"),
        ("INVESTMENT", "Investment"),
    ]

    name = models.CharField(max_length=100)
    category_type = models.CharField(max_length=20, choices=CATEGORY_TYPES)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="categories")
    icon = models.CharField(max_length=50, blank=True, null=True)  # For UI display

    def __str__(self):
        return f"{self.name} ({self.get_category_type_display()})"

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]


class Transaction(models.Model):
    """Model for all financial transactions"""

    TRANSACTION_TYPES = [
        ("INCOME", "Income"),
        ("EXPENSE", "Expense"),
        ("TRANSFER", "Transfer"),
    ]

    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name="transactions")
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0.01)])
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="transactions"
    )
    description = models.CharField(max_length=255)
    date = models.DateField(default=timezone.now)
    is_reconciled = models.BooleanField(default=False)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.date}: {self.description} - {self.amount}"

    class Meta:
        ordering = ["-date", "-created_at"]


# Signal handlers for Transaction model
@receiver(post_save, sender=Transaction)
def update_account_balance_on_save(sender, instance, created, **kwargs):
    """Update account balance when a transaction is created or updated"""
    if created:
        # New transaction - simply add or subtract from account balance
        if instance.transaction_type == "INCOME":
            instance.account.balance += instance.amount
        elif instance.transaction_type == "EXPENSE":
            instance.account.balance -= instance.amount
    else:
        # For updates, we need to fetch the original instance
        try:
            old_transaction = Transaction.objects.get(pk=instance.pk)
            
            # Reverse the effect of the old transaction
            if old_transaction.transaction_type == "INCOME":
                instance.account.balance -= old_transaction.amount
            elif old_transaction.transaction_type == "EXPENSE":
                instance.account.balance += old_transaction.amount
                
            # Apply the effect of the updated transaction
            if instance.transaction_type == "INCOME":
                instance.account.balance += instance.amount
            elif instance.transaction_type == "EXPENSE":
                instance.account.balance -= instance.amount
        except Transaction.DoesNotExist:
            pass  # Handle this gracefully
            
    instance.account.save(update_fields=["balance"])


@receiver(post_delete, sender=Transaction)
def update_account_balance_on_delete(sender, instance, **kwargs):
    """Update account balance when a transaction is deleted"""
    if instance.transaction_type == "INCOME":
        instance.account.balance -= instance.amount
    elif instance.transaction_type == "EXPENSE":
        instance.account.balance += instance.amount
    
    instance.account.save(update_fields=["balance"])


class RecurringTransaction(models.Model):
    """Model for scheduled recurring transactions like salary, bills, etc."""

    FREQUENCY_CHOICES = [
        ("DAILY", "Daily"),
        ("WEEKLY", "Weekly"),
        ("BIWEEKLY", "Bi-weekly"),
        ("MONTHLY", "Monthly"),
        ("QUARTERLY", "Quarterly"),
        ("ANNUALLY", "Annually"),
    ]

    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name="recurring_transactions")
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0.01)])
    transaction_type = models.CharField(max_length=20, choices=Transaction.TRANSACTION_TYPES)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="recurring_transactions"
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
        ordering = ["-start_date"]


class Budget(models.Model):
    """Budget model for setting spending limits by category"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="budgets")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="budgets")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    period_start = models.DateField()
    period_end = models.DateField()

    def __str__(self):
        return f"{self.category.name} Budget: {self.amount}"

    class Meta:
        ordering = ["period_start", "category"]


class Forecast(models.Model):
    """Financial forecasts based on transaction history"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="forecasts")
    date = models.DateField()
    projected_balance = models.DecimalField(max_digits=12, decimal_places=2)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Forecast for {self.date}: {self.projected_balance}"

    class Meta:
        ordering = ["date"]
