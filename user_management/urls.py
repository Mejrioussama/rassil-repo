from django.urls import path
from . import views

app_name = 'user_management'

urlpatterns = [
    path('', views.user_home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('profile/<int:user_id>/', views.profile_view, name='profile'),
]
