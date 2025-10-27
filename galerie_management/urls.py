"""
URLs pour le module Gestion de la Galerie & Organisation Intelligente

Ce module gère :
- Organisation automatique par catégories ou styles (détection IA)
- Ajout automatique de métadonnées (tags, artistes similaires, style)
- Recherche intelligente (reconnaissance d'image ou recherche sémantique)
- Système de recommandations basé sur les préférences de l'utilisateur
"""

from django.urls import path
from . import views

app_name = 'galerie_management'

urlpatterns = [
    path('', views.gallery_home, name='home'),  # Root path for this app, named 'home' to match template
    path('gallery/', views.gallery_home, name='gallery_home'),  # Correct path without leading slash
    path('artwork/<int:pk>/', views.artwork_detail, name='artwork_detail'),
    # TODO: Ajouter les autres URLs
    # path('artworks/', views.artwork_list, name='artwork_list'),
    # path('search/', views.search_artworks, name='search'),
    # path('categories/', views.category_list, name='categories'),
    # path('recommendations/', views.recommendations, name='recommendations'),
]
