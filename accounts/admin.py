from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, BlockList

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'role', 'rose_balance', 'is_blocked', 'date_joined']
    list_filter = ['role', 'is_blocked', 'date_joined']
    search_fields = ['username', 'email']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('ML Stream', {'fields': ('role', 'profile_picture', 'bio', 'is_blocked', 'rose_balance')}),
    )

@admin.register(BlockList)
class BlockListAdmin(admin.ModelAdmin):
    list_display = ['blocker', 'blocked', 'created_at']
    search_fields = ['blocker__username', 'blocked__username']
