from django.db import models

# Create your models here.

class Income(models.Model):
    incomeid = models.AutoField(primary_key=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    owner = models.ForeignKey('User', null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f"Income: {self.amount}"
    
class Expenses(models.Model):
    expensesid = models.AutoField(primary_key=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=100)
    owner = models.ForeignKey('User', null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f"Expense: {self.amount} for {self.category}"
    
class User(models.Model):
    userid = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    # store plain text for now (consider using Django auth or hashing in future)
    password = models.CharField(max_length=100)

    def __str__(self):
        return self.name
    
class Budget(models.Model):
    budgetid = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    spent = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    owner = models.ForeignKey('User', null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f"Budget: {self.name} with amount {self.amount}"


class Product(models.Model):
    productid = models.AutoField(primary_key=True)
    name = models.CharField(max_length=150)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    budget = models.ForeignKey('Budget', null=True, blank=True, on_delete=models.SET_NULL, related_name='products')
    owner = models.ForeignKey('User', null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f"Product: {self.name} (${self.amount})"
