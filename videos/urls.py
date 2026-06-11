from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('video/<int:video_id>/', views.video_detail, name='video_detail'),
    path('video/<int:video_id>/like/', views.like_video, name='like_video'),
    path('video/<int:video_id>/share/', views.share_video, name='share_video'),
    path('video/add/', views.add_video, name='add_video'),
    path('video/<int:video_id>/delete/', views.delete_video, name='delete_video'),
    path('gift/<str:username>/', views.gift_roses_profile, name='gift_roses_profile'),
]
