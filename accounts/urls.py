from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    path('panel/', views.user_panel, name='user_panel'),
]
