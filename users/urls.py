from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('activate/<uid64>/<token>/', views.activate, name='activate'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('edit_profile/', views.edit_profile, name='edit_profile'),
    path('password_change/', views.password_change, name='password_change'),
    path('reset_password/', views.reset_password, name='reset_password'),
    path('confirm_email/', views.confirm_email, name='confirm_email'),
    path('about/', views.about, name='about'),
    path('services/', views.services, name='services'),
    path('passchange/<uidb64>/<token>/', views.password_change_confirm, name='password_change_confirm'),

]
