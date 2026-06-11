from django.contrib import admin
from .models import Video, Like, Comment, Share

@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ['title', 'owner', 'category', 'is_live', 'views', 'created_at']
    list_filter = ['category', 'is_live', 'created_at']
    search_fields = ['title', 'description', 'owner__username']

@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ['user', 'video', 'created_at']

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'video', 'comment', 'created_at']

@admin.register(Share)
class ShareAdmin(admin.ModelAdmin):
    list_display = ['user', 'video', 'created_at']
