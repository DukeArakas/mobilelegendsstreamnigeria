from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from .models import Message
from accounts.models import User

@login_required
def inbox(request):
    msgs = Message.objects.filter(receiver=request.user)
    return render(request, 'messaging/inbox.html', {'messages': msgs})

@login_required
def message_detail(request, msg_id):
    msg = get_object_or_404(Message, id=msg_id, receiver=request.user)
    if not msg.is_read:
        msg.is_read = True
        msg.save()
    return render(request, 'messaging/detail.html', {'message': msg})

@login_required
def delete_message(request, msg_id):
    msg = get_object_or_404(Message, id=msg_id, receiver=request.user)
    if request.method == 'POST':
        msg.delete()
        messages.success(request, 'Message deleted.')
    return redirect('inbox')

@login_required
def bulk_delete(request):
    if request.method == 'POST':
        ids = request.POST.getlist('msg_ids')
        Message.objects.filter(id__in=ids, receiver=request.user).delete()
        messages.success(request, 'Messages deleted.')
    return redirect('inbox')

@login_required
def send_message(request):
    if not request.user.is_admin_user():
        return HttpResponseForbidden()
    if request.method == 'POST':
        receiver_id = request.POST.get('receiver')
        subject = request.POST.get('subject')
        body = request.POST.get('body')
        send_to_all = request.POST.get('send_to_all')
        
        if send_to_all:
            for user in User.objects.filter(is_blocked=False).exclude(id=request.user.id):
                Message.objects.create(
                    sender=request.user,
                    receiver=user,
                    subject=subject,
                    body=body,
                )
            messages.success(request, 'Batch message sent to all users.')
        elif receiver_id:
            receiver = get_object_or_404(User, id=receiver_id)
            Message.objects.create(
                sender=request.user,
                receiver=receiver,
                subject=subject,
                body=body,
            )
            messages.success(request, f'Message sent to {receiver.username}.')
        return redirect('dashboard')
    
    users = User.objects.filter(is_blocked=False).exclude(id=request.user.id)
    return render(request, 'messaging/send.html', {'users': users})
