from django.db import models
from django.utils import timezone
from accounts.models import User

class RoseTransaction(models.Model):
    TX_TYPES = [
        ('gift', 'Gift'),
        ('topup', 'Top Up'),
        ('withdrawal', 'Withdrawal'),
    ]
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_roses', null=True, blank=True)
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_roses', null=True, blank=True)
    amount = models.PositiveIntegerField()
    transaction_type = models.CharField(max_length=20, choices=TX_TYPES)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.transaction_type}: {self.amount} Roses"


class WithdrawalRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='withdrawals')
    amount = models.PositiveIntegerField()
    bank_name = models.CharField(max_length=100)
    account_number = models.CharField(max_length=100)
    account_name = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user} - {self.amount} Roses"


class TopUpSetting(models.Model):
    package_name = models.CharField(max_length=50)
    rose_amount = models.PositiveIntegerField()
    price = models.CharField(max_length=50)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.package_name


class ContactSetting(models.Model):
    whatsapp = models.CharField(max_length=100, blank=True)
    telegram = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    min_withdrawal = models.PositiveIntegerField(default=100)

    def __str__(self):
        return 'Contact Settings'

    class Meta:
        verbose_name = 'Contact Setting'
        verbose_name_plural = 'Contact Settings'
