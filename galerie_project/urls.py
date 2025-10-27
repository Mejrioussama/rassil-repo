"""
URL configuration for galerie_project project.

Galerie d'Art Générative et Interactive
---------------------------------------
Plateforme web permettant de générer, partager et explorer des œuvres d'art grâce à l'IA

Structure des URLs :
- /admin/ : Interface d'administration Django
- /api/ : API REST (si nécessaire)
- /creation/ : Module de création et génération IA
- /gallery/ : Module de gestion de la galerie
- /social/ : Module social et communautaire
- /accounts/ : Module de gestion des utilisateurs
- /dashboard/ : Module d'administration et tableau de bord
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from galerie_management import views as galerie_views

urlpatterns = [
    # Administration Django
    path("admin/", admin.site.urls),
    
    # Page d'accueil
    path("", galerie_views.home, name="home"),  # Root URL for homepage
    path("galerie/", galerie_views.home, name="galerie_home"),
    
    # Module 1: Création & Génération IA
    path("creation/", include("creation_ia.urls")),
    
    # Module 2: Gestion de la Galerie & Organisation Intelligente
    path("gallery/", include("galerie_management.urls")),
    
    # Module 3: Gestion Sociale & Communautaire
    path("social/", include("social_community.urls")),
    
    # Module 4: Gestion des Utilisateurs & Personnalisation
    path("accounts/", include("user_management.urls")),
    
    # Module 5: Administration & Tableau de Bord
    path("dashboard/", include("admin_dashboard.urls")),

    # Module 6: Analyse des Émotions dans l'Art
    path("emotions/", include("art_emotion.urls")),
]

# Servir les fichiers media en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
