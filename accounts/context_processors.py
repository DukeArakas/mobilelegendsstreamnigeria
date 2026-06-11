from .models import BlockList

def user_role(request):
    context = {}
    if request.user.is_authenticated:
        context['is_admin'] = request.user.is_admin_user()
        context['is_superadmin'] = request.user.is_superadmin()
        context['is_user'] = request.user.role == 'user'
        context['blocked_user_ids'] = list(
            BlockList.objects.filter(blocker=request.user).values_list('blocked_id', flat=True)
        ) + list(
            BlockList.objects.filter(blocked=request.user).values_list('blocker_id', flat=True)
        )
    return context
