from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.db.models import Count, Q
from accounts.models import User, BlockList
from accounts.forms import AdminUserEditForm
from videos.models import Video, Like, Comment, Share
from messaging.models import Message
from wallet.models import RoseTransaction, WithdrawalRequest, TopUpSetting, ContactSetting

def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_admin_user():
            return HttpResponseForbidden()
        return view_func(request, *args, **kwargs)
    return wrapper

def superadmin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_superadmin():
            return HttpResponseForbidden()
        return view_func(request, *args, **kwargs)
    return wrapper

@login_required
def dashboard(request):
    if request.user.is_superadmin():
        return super_admin_dashboard(request)
    elif request.user.is_admin_user():
        return admin_dashboard(request)
    return redirect('home')

@admin_required
def admin_dashboard(request):
    total_users = User.objects.filter(role='user').count()
    total_videos = Video.objects.count()
    total_messages = Message.objects.count()
    pending_withdrawals = WithdrawalRequest.objects.filter(status='pending').count()
    users = User.objects.filter(role='user').order_by('-date_joined')[:20]
    videos = Video.objects.select_related('owner').order_by('-created_at')[:20]
    withdrawals = WithdrawalRequest.objects.filter(status='pending').order_by('-created_at')
    
    return render(request, 'dashboard/admin.html', {
        'total_users': total_users,
        'total_videos': total_videos,
        'total_messages': total_messages,
        'pending_withdrawals': pending_withdrawals,
        'users': users,
        'videos': videos,
        'withdrawals': withdrawals,
    })

@login_required
def super_admin_dashboard(request):
    if not request.user.is_superadmin():
        return HttpResponseForbidden()
    total_users = User.objects.count()
    total_videos = Video.objects.count()
    total_roses = sum(u.rose_balance for u in User.objects.all())
    pending_withdrawals = WithdrawalRequest.objects.filter(status='pending').count()
    users = User.objects.all().order_by('-date_joined')[:20]
    videos = Video.objects.select_related('owner').order_by('-created_at')[:20]
    withdrawals = WithdrawalRequest.objects.filter(status='pending').order_by('-created_at')
    
    return render(request, 'dashboard/superadmin.html', {
        'total_users': total_users,
        'total_videos': total_videos,
        'total_roses': total_roses,
        'pending_withdrawals': pending_withdrawals,
        'users': users,
        'videos': videos,
        'withdrawals': withdrawals,
    })

@admin_required
def manage_users(request):
    users = User.objects.filter(role='user').order_by('-date_joined')
    return render(request, 'dashboard/manage_users.html', {'users': users})

@admin_required
def edit_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        form = AdminUserEditForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f'User {user.username} updated.')
            return redirect('manage_users')
    else:
        form = AdminUserEditForm(instance=user)
    return render(request, 'dashboard/edit_user.html', {'form': form, 'edit_user': user})

@admin_required
def manage_videos(request):
    videos = Video.objects.select_related('owner').order_by('-created_at')
    return render(request, 'dashboard/manage_videos.html', {'videos': videos})

@admin_required
def approve_withdrawal(request, wr_id):
    wr = get_object_or_404(WithdrawalRequest, id=wr_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'approve':
            wr.status = 'approved'
            wr.approved_at = timezone_now()
            wr.save()
            Message.objects.create(
                sender=request.user,
                receiver=wr.user,
                subject='Withdrawal Approved',
                body=f'Your withdrawal request of {wr.amount} Roses has been approved and credited to your bank account.'
            )
            messages.success(request, 'Withdrawal approved.')
        elif action == 'reject':
            wr.user.rose_balance += wr.amount
            wr.user.save()
            wr.status = 'rejected'
            wr.save()
            Message.objects.create(
                sender=request.user,
                receiver=wr.user,
                subject='Withdrawal Rejected',
                body=f'Your withdrawal request of {wr.amount} Roses has been rejected. Roses have been refunded.'
            )
            messages.success(request, 'Withdrawal rejected.')
    return redirect('dashboard')

from django.utils.timezone import now as timezone_now

@superadmin_required
def role_management(request):
    users = User.objects.exclude(role='superadmin')
    return render(request, 'dashboard/role_management.html', {'users': users})

@superadmin_required
def toggle_role(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        if user.role == 'user':
            user.role = 'admin'
        elif user.role == 'admin':
            user.role = 'user'
        user.save()
        messages.success(request, f'{user.username} is now {user.role}.')
    return redirect('role_management')

@superadmin_required
def rose_management(request):
    users = User.objects.all().order_by('-rose_balance')
    transactions = RoseTransaction.objects.all().order_by('-date')[:50]
    return render(request, 'dashboard/rose_management.html', {
        'users': users,
        'transactions': transactions,
    })

@superadmin_required
def add_roses(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        amount = int(request.POST.get('amount', 0))
        if amount > 0:
            user.rose_balance += amount
            user.save()
            RoseTransaction.objects.create(
                receiver=user,
                amount=amount,
                transaction_type='topup'
            )
            messages.success(request, f'Added {amount} Roses to {user.username}.')
    return redirect('rose_management')

@superadmin_required
def deduct_roses(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        amount = int(request.POST.get('amount', 0))
        if amount > 0 and user.rose_balance >= amount:
            user.rose_balance -= amount
            user.save()
            RoseTransaction.objects.create(
                sender=user,
                amount=amount,
                transaction_type='withdrawal'
            )
            messages.success(request, f'Deducted {amount} Roses from {user.username}.')
        else:
            messages.error(request, 'Insufficient balance.')
    return redirect('rose_management')

@superadmin_required
def contact_settings(request):
    contact, created = ContactSetting.objects.get_or_create(id=1)
    if request.method == 'POST':
        contact.whatsapp = request.POST.get('whatsapp', '')
        contact.telegram = request.POST.get('telegram', '')
        contact.email = request.POST.get('email', '')
        contact.min_withdrawal = int(request.POST.get('min_withdrawal', 100))
        contact.save()
        messages.success(request, 'Contact settings updated.')
        return redirect('contact_settings')
    return render(request, 'dashboard/contact_settings.html', {'contact': contact})

@superadmin_required
def topup_settings(request):
    packages = TopUpSetting.objects.all()
    if request.method == 'POST':
        name = request.POST.get('package_name')
        amount = int(request.POST.get('rose_amount'))
        price = request.POST.get('price')
        TopUpSetting.objects.create(package_name=name, rose_amount=amount, price=price)
        messages.success(request, 'Package added.')
        return redirect('topup_settings')
    return render(request, 'dashboard/topup_settings.html', {'packages': packages})

@superadmin_required
def delete_package(request, pkg_id):
    pkg = get_object_or_404(TopUpSetting, id=pkg_id)
    pkg.delete()
    messages.success(request, 'Package deleted.')
    return redirect('topup_settings')
