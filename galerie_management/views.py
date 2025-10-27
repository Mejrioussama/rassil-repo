from django.shortcuts import render, get_object_or_404
from .models import Artwork

def home(request):
    """
    Page d'accueil de la Galerie d'Art Générative et Interactive
    """
    context = {
        'page_title': 'Accueil - Galerie d\'Art IA',
    }
    return render(request, 'home.html', context)

def gallery_home(request):
    """
    Page principale de la galerie d'œuvres
    """
    artworks = Artwork.objects.all()
    context = {
        'page_title': 'Galerie',
        'artworks': artworks,
    }
    return render(request, 'galerie_management/gallery.html', context)

def artwork_detail(request, pk):
    artwork = get_object_or_404(Artwork, pk=pk)
    context = {
        'page_title': artwork.title,
        'artwork': artwork,
    }
    return render(request, 'galerie_management/artwork_detail.html', context)
