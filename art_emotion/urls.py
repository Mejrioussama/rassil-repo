from django.urls import path
from . import views

app_name = 'art_emotion'

urlpatterns = [
    # Artwork emotion analysis
    path('analyze/<int:artwork_id>/', views.analyze_artwork_emotion, name='analyze_artwork_emotion'),
    path('artwork/<int:artwork_id>/emotions/', views.artwork_emotion_detail, name='artwork_emotion_detail'),
    
    # Direct upload and analysis
    path('upload/', views.upload_and_analyze, name='upload_and_analyze'),
    
    # Emotion gallery
    path('gallery/', views.emotion_gallery, name='emotion_gallery'),
    path('gallery/<str:emotion_name>/', views.emotion_gallery, name='emotion_gallery_filtered'),
]
