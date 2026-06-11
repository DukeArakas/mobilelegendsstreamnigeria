from .models import ContactSetting

def rose_balance(request):
    context = {}
    if request.user.is_authenticated:
        context['rose_balance'] = request.user.rose_balance
    # Get or create default contact settings
    try:
        context['contact_settings'] = ContactSetting.objects.first()
    except:
        context['contact_settings'] = None
    return context
