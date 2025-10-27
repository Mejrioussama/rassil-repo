"""
URLs pour le module Création & Génération IA

Ce module gère :
- Génération d'images à partir de texte (prompt-to-image)
- Sélection ou suggestion de styles artistiques via IA
- Amélioration automatique d'images (upscaling, colorisation, retouches)
- Génération automatique de titres et descriptions
"""

from django.urls import path
from . import views

app_name = 'creation_ia'

urlpatterns = [
    path('', views.creation_home, name='home'),
]
