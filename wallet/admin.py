from django.contrib import admin
from .models import RoseTransaction, WithdrawalRequest

@admin.register(RoseTransaction)
class RoseTransactionAdmin(admin.ModelAdmin):
    list_display = ['sender', 'receiver', 'amount', 'transaction_type', 'date']
    list_filter = ['transaction_type', 'date']

@admin.register(WithdrawalRequest)
class WithdrawalRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'amount', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    actions = ['approve_requests']

    def approve_requests(self, request, queryset):
        for wr in queryset.filter(status='pending'):
            wr.status = 'approved'
            wr.approved_at = timezone.now()
            wr.save()
            # Send notification
            from messaging.models import Message
            Message.objects.create(
                sender=request.user,
                receiver=wr.user,
                subject='Withdrawal Approved',
                body=f'Your withdrawal request of {wr.amount} Roses has been approved and credited to your bank account.'
            )
    approve_requests.short_description = 'Approve selected withdrawals'
