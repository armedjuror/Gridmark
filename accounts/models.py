from django.contrib.auth.models import AbstractUser
from django.db import models


class Role(models.Model):
    name = models.CharField(max_length=64, unique=True)
    permissions = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class ClientTier(models.Model):
    name = models.CharField(max_length=64, unique=True)
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2)
    included_credits = models.IntegerField()
    max_stored_creatives = models.IntegerField()
    credit_rollover_allowed = models.BooleanField(default=False)
    max_rollover_credits = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Client(models.Model):
    name = models.CharField(max_length=128)
    tier = models.ForeignKey(ClientTier, on_delete=models.PROTECT, related_name='clients')
    credit_balance = models.IntegerField(default=0)
    booked_credits = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    @property
    def available_credits(self):
        return self.credit_balance - self.booked_credits


class User(AbstractUser):
    client = models.ForeignKey(
        Client, null=True, blank=True, on_delete=models.CASCADE, related_name='users'
    )
    role = models.ForeignKey(
        Role, null=True, blank=True, on_delete=models.SET_NULL, related_name='users'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.username


class CreditLedger(models.Model):
    class EntryType(models.TextChoices):
        BOOKED = 'booked'
        DEDUCTED = 'deducted'
        GRANTED = 'granted'
        RELEASED = 'released'

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='ledger')
    amount = models.IntegerField()
    entry_type = models.CharField(max_length=16, choices=EntryType.choices)
    reference_id = models.CharField(max_length=128, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
