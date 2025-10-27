from django.contrib import admin
from .models import Emotion, ArtworkEmotion

@admin.register(Emotion)
class EmotionAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(ArtworkEmotion)
class ArtworkEmotionAdmin(admin.ModelAdmin):
    list_display = ('artwork', 'emotion', 'score')
    list_filter = ('emotion',)
    search_fields = ('artwork__title', 'emotion__name')
    raw_id_fields = ('artwork', 'emotion')
