from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from decimal import Decimal

from .models import Account, Category, Transaction

User = get_user_model()


class AccountModelTests(TestCase):
    """Tests for the Account model"""

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpassword",
        )
        self.account = Account.objects.create(
            name="Test Checking",
            account_type="CHECKING",
            balance=Decimal("1000.00"),
            user=self.user,
        )

    def test_account_creation(self):
        """Test basic account creation"""
        self.assertEqual(self.account.name, "Test Checking")
        self.assertEqual(self.account.account_type, "CHECKING")
        self.assertEqual(self.account.balance, Decimal("1000.00"))
        self.assertEqual(self.account.user, self.user)
        self.assertTrue(self.account.is_active)
        self.assertIsNotNone(self.account.created_at)
        self.assertIsNotNone(self.account.updated_at)

    def test_account_str_method(self):
        """Test the __str__ method"""
        self.assertEqual(str(self.account), "Test Checking (Checking Account)")


class CategoryModelTests(TestCase):
    """Tests for the Category model"""

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpassword",
        )
        self.category = Category.objects.create(
            name="Groceries",
            category_type="EXPENSE",
            user=self.user,
        )

    def test_category_creation(self):
        """Test basic category creation"""
        self.assertEqual(self.category.name, "Groceries")
        self.assertEqual(self.category.category_type, "EXPENSE")
        self.assertEqual(self.category.user, self.user)

    def test_category_str_method(self):
        """Test the __str__ method"""
        self.assertEqual(str(self.category), "Groceries (Expense)")


class TransactionModelTests(TestCase):
    """Tests for the Transaction model"""

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpassword",
        )
        self.account = Account.objects.create(
            name="Test Checking",
            account_type="CHECKING",
            balance=Decimal("1000.00"),
            user=self.user,
        )
        self.expense_category = Category.objects.create(
            name="Groceries",
            category_type="EXPENSE",
            user=self.user,
        )
        self.income_category = Category.objects.create(
            name="Salary",
            category_type="INCOME",
            user=self.user,
        )

    def test_income_transaction(self):
        """Test creating an income transaction updates the account balance"""
        initial_balance = self.account.balance
        income_amount = Decimal("500.00")

        transaction = Transaction.objects.create(
            account=self.account,
            amount=income_amount,
            transaction_type="INCOME",
            category=self.income_category,
            description="Paycheck",
            date=timezone.now().date(),
        )

        # Refresh the account from the database
        self.account.refresh_from_db()

        # Check that the account balance increased by the income amount
        self.assertEqual(self.account.balance, initial_balance + income_amount)
        self.assertEqual(transaction.description, "Paycheck")

    def test_expense_transaction(self):
        """Test creating an expense transaction updates the account balance"""
        initial_balance = self.account.balance
        expense_amount = Decimal("50.00")

        transaction = Transaction.objects.create(
            account=self.account,
            amount=expense_amount,
            transaction_type="EXPENSE",
            category=self.expense_category,
            description="Grocery shopping",
            date=timezone.now().date(),
        )

        # Refresh the account from the database
        self.account.refresh_from_db()

        # Check that the account balance decreased by the expense amount
        self.assertEqual(self.account.balance, initial_balance - expense_amount)
        self.assertEqual(transaction.description, "Grocery shopping")

    def test_transaction_str_method(self):
        """Test the __str__ method"""
        today = timezone.now().date()
        transaction = Transaction.objects.create(
            account=self.account,
            amount=Decimal("75.00"),
            transaction_type="EXPENSE",
            category=self.expense_category,
            description="Grocery shopping",
            date=today,
        )
        
        expected_str = f"{today}: Grocery shopping - 75.00"
        self.assertEqual(str(transaction), expected_str)
