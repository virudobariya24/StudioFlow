from django.urls import path

from . import views

app_name = 'admin_management'

urlpatterns = [
    path('', views.admin_dashboard, name='dashboard'),
]
