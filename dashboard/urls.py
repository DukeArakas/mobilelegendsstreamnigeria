from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/users/', views.manage_users, name='manage_users'),
    path('dashboard/users/<int:user_id>/edit/', views.edit_user, name='edit_user'),
    path('dashboard/videos/', views.manage_videos, name='manage_videos'),
    path('dashboard/withdrawals/<int:wr_id>/approve/', views.approve_withdrawal, name='approve_withdrawal'),
    path('dashboard/roles/', views.role_management, name='role_management'),
    path('dashboard/roles/<int:user_id>/toggle/', views.toggle_role, name='toggle_role'),
    path('admin/rose-management/', views.rose_management, name='rose_management'),
    path('admin/roses/<int:user_id>/add/', views.add_roses, name='add_roses'),
    path('admin/roses/<int:user_id>/deduct/', views.deduct_roses, name='deduct_roses'),
    path('admin/contact-settings/', views.contact_settings, name='contact_settings'),
    path('admin/topup-settings/', views.topup_settings, name='topup_settings'),
    path('admin/topup-settings/<int:pkg_id>/delete/', views.delete_package, name='delete_package'),
]
