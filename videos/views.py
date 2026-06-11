from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseForbidden
from django.contrib import messages
from django.db.models import Q, Count
from .models import Video, Like, Comment, Share
from accounts.models import BlockList, User
from wallet.models import RoseTransaction

@login_required
def home(request):
    blocked = list(
        BlockList.objects.filter(blocker=request.user).values_list('blocked_id', flat=True)
    ) + list(
        BlockList.objects.filter(blocked=request.user).values_list('blocker_id', flat=True)
    )
    
    live_streams = Video.objects.filter(is_live=True).exclude(owner_id__in=blocked).order_by('-created_at')[:6]
    popular = Video.objects.filter(category='popular').exclude(owner_id__in=blocked).order_by('-views')[:6]
    recent = Video.objects.filter(category='recent', is_live=False).exclude(owner_id__in=blocked).order_by('-created_at')[:6]
    most_watched = Video.objects.filter(category='most_watched').exclude(owner_id__in=blocked).order_by('-views')[:6]
    
    return render(request, 'videos/home.html', {
        'live_streams': live_streams,
        'popular': popular,
        'recent': recent,
        'most_watched': most_watched,
    })

@login_required
def video_detail(request, video_id):
    video = get_object_or_404(Video, id=video_id)
    
    # Check block
    if BlockList.objects.filter(
        Q(blocker=request.user, blocked=video.owner) |
        Q(blocker=video.owner, blocked=request.user)
    ).exists():
        return render(request, 'videos/blocked_video.html', {'video': video})
    
    if request.method == 'POST':
        if 'comment' in request.POST:
            text = request.POST.get('comment', '').strip()
            if text:
                Comment.objects.create(user=request.user, video=video, comment=text)
        elif 'gift_roses' in request.POST:
            amount = int(request.POST.get('rose_amount', 0))
            if amount > 0 and request.user.rose_balance >= amount:
                request.user.rose_balance -= amount
                request.user.save()
                video.owner.rose_balance += amount
                video.owner.save()
                RoseTransaction.objects.create(
                    sender=request.user,
                    receiver=video.owner,
                    amount=amount,
                    transaction_type='gift'
                )
                messages.success(request, f'Gifted {amount} Roses!')
            else:
                messages.error(request, 'Insufficient Roses.')
        return redirect('video_detail', video_id=video.id)
    
    video.views += 1
    video.save()
    
    comments = video.comments.select_related('user').order_by('-created_at')[:6]
    is_liked = Like.objects.filter(user=request.user, video=video).exists()
    is_shared = Share.objects.filter(user=request.user, video=video).exists()
    can_view_roses = request.user.can_view_rose_count(video.owner)
    
    return render(request, 'videos/detail.html', {
        'video': video,
        'comments': comments,
        'is_liked': is_liked,
        'is_shared': is_shared,
        'can_view_roses': can_view_roses,
    })

@login_required
def like_video(request, video_id):
    if request.method == 'POST':
        video = get_object_or_404(Video, id=video_id)
        like, created = Like.objects.get_or_create(user=request.user, video=video)
        if not created:
            like.delete()
        return JsonResponse({'likes': video.like_count(), 'liked': created})
    return JsonResponse({'error': 'Invalid request'})

@login_required
def share_video(request, video_id):
    if request.method == 'POST':
        video = get_object_or_404(Video, id=video_id)
        Share.objects.get_or_create(user=request.user, video=video)
        return JsonResponse({'shares': video.share_count()})
    return JsonResponse({'error': 'Invalid request'})

@login_required
def add_video(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        youtube_url = request.POST.get('youtube_url')
        category = request.POST.get('category', 'recent')
        is_live = request.POST.get('is_live') == 'on'
        thumbnail = request.FILES.get('thumbnail')
        
        Video.objects.create(
            owner=request.user,
            title=title,
            description=description,
            youtube_url=youtube_url,
            category=category,
            is_live=is_live,
            thumbnail=thumbnail,
        )
        messages.success(request, 'Video posted!')
        return redirect('home')
    return render(request, 'videos/add.html')

@login_required
def delete_video(request, video_id):
    video = get_object_or_404(Video, id=video_id)
    if video.owner != request.user and not request.user.is_admin_user():
        return HttpResponseForbidden()
    if request.method == 'POST':
        video.delete()
        messages.success(request, 'Video deleted.')
        return redirect('home')
    return render(request, 'videos/delete.html', {'video': video})

@login_required
def gift_roses_profile(request, username):
    receiver = get_object_or_404(User, username=username)
    if request.method == 'POST':
        amount = int(request.POST.get('rose_amount', 0))
        if amount > 0 and request.user.rose_balance >= amount:
            request.user.rose_balance -= amount
            request.user.save()
            receiver.rose_balance += amount
            receiver.save()
            RoseTransaction.objects.create(
                sender=request.user,
                receiver=receiver,
                amount=amount,
                transaction_type='gift'
            )
            messages.success(request, f'Gifted {amount} Roses to {receiver.username}!')
        else:
            messages.error(request, 'Insufficient Roses.')
        return redirect('user_profile', username=username)
    return redirect('user_profile', username=username)
