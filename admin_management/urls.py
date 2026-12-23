from django.urls import path

from . import views

app_name = 'admin_management'

urlpatterns = [
    path('', views.admin_dashboard, name='dashboard'),
    path('login/', views.admin_login, name='login'),
    path('logout/', views.admin_logout, name='logout'),
    path('services/', views.admin_services, name='services'),
    path('staff/', views.admin_staff, name='staff'),
    path('appointments/', views.admin_appointments, name='appointments'),
    path('users/', views.admin_users, name='users'),
]
