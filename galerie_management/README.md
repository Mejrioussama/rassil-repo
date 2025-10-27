# Guide de Développement - Module Galerie & Organisation Intelligente

## Responsabilité
Gestion de la galerie d'œuvres et organisation intelligente des contenus.

## Fonctionnalités à implémenter

### 1. Organisation automatique par catégories/styles
- Détection automatique du style avec modèles IA
- Classification par catégories (abstrait, portrait, paysage, etc.)
- Clustering d'œuvres similaires

### 2. Ajout automatique de métadonnées
- Extraction de tags avec modèles de vision
- Détection d'objets et scènes
- Analyse de couleurs dominantes
- Suggestions d'artistes similaires

### 3. Recherche intelligente
- Recherche par texte (sémantique)
- Recherche par image (similarité visuelle)
- Filtres avancés (style, couleur, date, popularité)
- Recherche inversée d'image

### 4. Système de recommandations
- Recommandations basées sur l'historique
- Analyse collaborative (utilisateurs similaires)
- Suggestions de découverte

## Structure des fichiers

```
galerie_management/
├── models.py          # Modèles: Category, Tag, Metadata, Recommendation
├── views.py           # Vues de la galerie
├── urls.py            # Routes
├── forms.py           # Formulaires de recherche/filtres
├── services/          # Services IA
│   ├── image_classifier.py
│   ├── metadata_extractor.py
│   ├── recommendation_engine.py
│   └── search_engine.py
├── templates/         # Templates HTML
│   └── galerie_management/
│       ├── gallery.html
│       ├── artwork_detail.html
│       ├── search.html
│       └── categories.html
└── static/            # CSS/JS spécifiques
    └── galerie_management/
```

## Modèles suggérés

```python
from django.db import models
from django.contrib.auth.models import User
from creation_ia.models import Artwork
from taggit.managers import TaggableManager

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True)
    
class ArtworkMetadata(models.Model):
    artwork = models.OneToOneField(Artwork, on_delete=models.CASCADE)
    tags = TaggableManager()
    dominant_colors = models.JSONField()  # Liste de couleurs RGB
    detected_objects = models.JSONField()  # Objets détectés
    style_confidence = models.JSONField()  # Confiance pour chaque style
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    embedding = models.JSONField()  # Vecteur d'embedding pour similarité
    
class ViewHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    artwork = models.ForeignKey(Artwork, on_delete=models.CASCADE)
    viewed_at = models.DateTimeField(auto_now_add=True)
    duration_seconds = models.IntegerField(default=0)
    
class Recommendation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    artwork = models.ForeignKey(Artwork, on_delete=models.CASCADE)
    score = models.FloatField()
    reason = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
```

## Services à implémenter

### Classification d'images
```python
from transformers import pipeline

classifier = pipeline("image-classification", model="...")

def classify_artwork(image_path):
    results = classifier(image_path)
    return results
```

### Extraction de métadonnées
```python
import cv2
import numpy as np

def extract_dominant_colors(image_path, k=5):
    image = cv2.imread(image_path)
    # Algorithme K-means pour couleurs dominantes
    ...
```

### Recherche sémantique avec Elasticsearch
```python
from elasticsearch_dsl import Document, Text, Keyword

class ArtworkDocument(Document):
    title = Text()
    description = Text()
    tags = Keyword(multi=True)
    
    class Index:
        name = 'artworks'
```

## Tâches à réaliser

- [ ] Créer les modèles de données
- [ ] Implémenter la classification automatique
- [ ] Développer l'extraction de métadonnées
- [ ] Créer le système de recherche
- [ ] Implémenter les recommandations
- [ ] Développer les vues et templates
- [ ] Intégrer Elasticsearch (optionnel)
- [ ] Créer les filtres avancés
- [ ] Implémenter la pagination
- [ ] Créer les tests unitaires

## Ressources

- [Django Taggit](https://django-taggit.readthedocs.io/)
- [Elasticsearch DSL](https://elasticsearch-dsl.readthedocs.io/)
- [OpenCV Documentation](https://docs.opencv.org/)
- [Transformers Documentation](https://huggingface.co/docs/transformers)
