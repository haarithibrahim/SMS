"""
URLs for core app.
"""
from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('users/', views.UserListView.as_view(), name='user-list'),
    path('users/create/', views.UserCreateView.as_view(), name='user-create'),
    path('users/<int:pk>/', views.UserDetailView.as_view(), name='user-detail'),
    path('me/', views.current_user, name='current-user'),
    path('change-password/', views.change_password, name='change-password'),
    path('2fa/setup/', views.setup_2fa, name='setup-2fa'),
    path('2fa/confirm/', views.confirm_2fa, name='confirm-2fa'),
    path('2fa/verify/', views.verify_2fa, name='verify-2fa'),
]


