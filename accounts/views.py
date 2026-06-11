from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponseForbidden
from django.db.models import Q
from .models import User, BlockList
from .forms import RegistrationForm, ProfileEditForm, AdminUserEditForm, CustomPasswordChangeForm
from videos.models import Video

def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})

def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            if user.is_blocked:
                messages.error(request, 'Your account has been blocked.')
                return redirect('login')
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html')

@login_required
def user_logout(request):
    logout(request)
    return redirect('login')

@login_required
def profile(request):
    videos = Video.objects.filter(owner=request.user).order_by('-created_at')
    return render(request, 'accounts/profile.html', {
        'profile_user': request.user,
        'videos': videos,
        'own_profile': True,
    })

@login_required
def profile_edit(request):
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        pw_form = CustomPasswordChangeForm(request.user, request.POST)
        if 'save_profile' in request.POST:
            if form.is_valid():
                form.save()
                messages.success(request, 'Profile updated.')
                return redirect('profile')
        elif 'change_password' in request.POST:
            if pw_form.is_valid():
                pw_form.save()
                update_session_auth_hash(request, pw_form.user)
                messages.success(request, 'Password changed.')
                return redirect('profile')
    else:
        form = ProfileEditForm(instance=request.user)
        pw_form = CustomPasswordChangeForm(request.user)
    return render(request, 'accounts/profile_edit.html', {
        'form': form,
        'pw_form': pw_form,
    })

@login_required
def user_profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    if profile_user == request.user:
        return redirect('profile')
    # Check block
    if BlockList.objects.filter(
        Q(blocker=request.user, blocked=profile_user) |
        Q(blocker=profile_user, blocked=request.user)
    ).exists():
        return render(request, 'accounts/blocked_profile.html', {'profile_user': profile_user})
    videos = Video.objects.filter(owner=profile_user, is_live=False).order_by('-created_at')
    is_blocked_by_me = BlockList.objects.filter(blocker=request.user, blocked=profile_user).exists()
    return render(request, 'accounts/profile.html', {
        'profile_user': profile_user,
        'videos': videos,
        'own_profile': False,
        'is_blocked_by_me': is_blocked_by_me,
    })

@login_required
def block_user(request, user_id):
    if request.method == 'POST':
        to_block = get_object_or_404(User, id=user_id)
        if to_block.is_admin_user():
            return HttpResponseForbidden("Cannot block admins.")
        if to_block == request.user:
            return HttpResponseForbidden("Cannot block yourself.")
        BlockList.objects.get_or_create(blocker=request.user, blocked=to_block)
        messages.success(request, f'Blocked {to_block.username}.')
        return redirect('user_profile', username=to_block.username)
    return redirect('home')

@login_required
def unblock_user(request, user_id):
    if request.method == 'POST':
        to_unblock = get_object_or_404(User, id=user_id)
        BlockList.objects.filter(blocker=request.user, blocked=to_unblock).delete()
        messages.success(request, f'Unblocked {to_unblock.username}.')
        return redirect('user_profile', username=to_unblock.username)
    return redirect('home')

@login_required
def search(request):
    query = request.GET.get('q', '')
    users = User.objects.none()
    videos = Video.objects.none()
    if query:
        users = User.objects.filter(
            Q(username__icontains=query) | Q(bio__icontains=query)
        ).exclude(id__in=request.session.get('blocked_user_ids', []))[:10]
        videos = Video.objects.filter(
            Q(title__icontains=query) | Q(description__icontains=query) | Q(category__icontains=query)
        ).exclude(
            Q(owner_id__in=request.session.get('blocked_user_ids', []))
        )[:10]
    return render(request, 'accounts/search.html', {
        'query': query,
        'users': users,
        'videos': videos,
    })
