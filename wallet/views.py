from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from .models import TopUpSetting, ContactSetting, WithdrawalRequest, RoseTransaction

@login_required
def topup(request):
    packages = TopUpSetting.objects.filter(is_active=True)
    contact = ContactSetting.objects.first()
    return render(request, 'wallet/topup.html', {
        'packages': packages,
        'contact': contact,
    })

@login_required
def withdraw(request):
    contact = ContactSetting.objects.first()
    min_withdrawal = contact.min_withdrawal if contact else 100
    
    if request.method == 'POST':
        amount = int(request.POST.get('amount', 0))
        bank_name = request.POST.get('bank_name')
        account_number = request.POST.get('account_number')
        account_name = request.POST.get('account_name')
        
        if amount < min_withdrawal:
            messages.error(request, f'Minimum withdrawal is {min_withdrawal} Roses.')
            return redirect('withdraw')
        
        if request.user.rose_balance < amount:
            messages.error(request, 'Insufficient Roses.')
            return redirect('withdraw')
        
        request.user.rose_balance -= amount
        request.user.save()
        
        WithdrawalRequest.objects.create(
            user=request.user,
            amount=amount,
            bank_name=bank_name,
            account_number=account_number,
            account_name=account_name,
        )
        RoseTransaction.objects.create(
            sender=request.user,
            amount=amount,
            transaction_type='withdrawal'
        )
        messages.success(request, 'Withdrawal request submitted.')
        return redirect('profile')
    
    return render(request, 'wallet/withdraw.html', {
        'min_withdrawal': min_withdrawal,
    })
