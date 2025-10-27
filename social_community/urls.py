from django.urls import path
from . import views

app_name = 'social_community'

urlpatterns = [
    path('', views.community_home, name='home'),
]
