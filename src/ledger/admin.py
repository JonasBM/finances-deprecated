from django.contrib import admin
from .models import (
    Account,
    Category,
    Transaction,
    RecurringTransaction,
    Budget,
    Forecast
)


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ('name', 'account_type', 'balance', 'user', 'is_active')
    list_filter = ('account_type', 'is_active')
    search_fields = ('name', 'user__username')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'category_type', 'user')
    list_filter = ('category_type',)
    search_fields = ('name', 'user__username')


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('date', 'description', 'amount', 'transaction_type', 
                   'account', 'category', 'is_reconciled')
    list_filter = ('transaction_type', 'is_reconciled', 'date')
    search_fields = ('description', 'notes', 'account__name')
    date_hierarchy = 'date'


@admin.register(RecurringTransaction)
class RecurringTransactionAdmin(admin.ModelAdmin):
    list_display = ('description', 'amount', 'frequency', 'transaction_type', 
                   'account', 'start_date', 'is_active')
    list_filter = ('frequency', 'transaction_type', 'is_active')
    search_fields = ('description', 'notes')
    date_hierarchy = 'start_date'


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ('category', 'amount', 'period_start', 'period_end', 'user')
    list_filter = ('period_start', 'period_end')
    search_fields = ('category__name', 'user__username')
    date_hierarchy = 'period_start'


@admin.register(Forecast)
class ForecastAdmin(admin.ModelAdmin):
    list_display = ('date', 'projected_balance', 'user', 'created_at')
    list_filter = ('date',)
    search_fields = ('notes', 'user__username')
    date_hierarchy = 'date'
