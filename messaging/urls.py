from django.urls import path
from . import views

urlpatterns = [
    path('inbox/', views.inbox, name='inbox'),
    path('inbox/<int:msg_id>/', views.message_detail, name='message_detail'),
    path('inbox/<int:msg_id>/delete/', views.delete_message, name='delete_message'),
    path('inbox/bulk-delete/', views.bulk_delete, name='bulk_delete'),
    path('send-message/', views.send_message, name='send_message'),
]
