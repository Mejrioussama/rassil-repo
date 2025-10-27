# Guide de Développement - Module Gestion Sociale & Communautaire

## Responsabilité
Gestion des interactions sociales et de la communauté autour des œuvres d'art.

## Fonctionnalités à implémenter

### 1. Système de likes, commentaires, partages et favoris
- Like/Unlike d'œuvres
- Système de commentaires avec réponses
- Partage sur réseaux sociaux
- Ajout aux favoris/collections personnelles

### 2. Détection automatique de spam et contenu inapproprié
- Modération automatique des commentaires
- Détection de spam avec modèles NLP
- Filtrage de contenu offensant
- Système de signalement

### 3. Classement des œuvres populaires
- Algorithme de popularité (likes, vues, partages)
- Tendances du moment
- Top artworks par période

### 4. Suggestions d'artistes et œuvres similaires
- Recommandations basées sur les goûts
- Artistes à suivre
- Œuvres similaires

## Structure des fichiers

```
social_community/
├── models.py          # Modèles: Like, Comment, Share, Favorite, Follow
├── views.py           # Vues sociales
├── urls.py            # Routes
├── forms.py           # Formulaires de commentaires
├── services/          # Services
│   ├── moderation.py
│   ├── spam_detector.py
│   └── engagement_calculator.py
├── templates/         # Templates HTML
│   └── social_community/
│       ├── comments.html
│       ├── popular.html
│       └── trending.html
└── static/            # CSS/JS spécifiques
    └── social_community/
```

## Modèles suggérés

```python
from django.db import models
from django.contrib.auth.models import User
from creation_ia.models import Artwork

class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    artwork = models.ForeignKey(Artwork, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'artwork')

class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    artwork = models.ForeignKey(Artwork, on_delete=models.CASCADE)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True)
    text = models.TextField()
    is_spam = models.BooleanField(default=False)
    is_moderated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class Share(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    artwork = models.ForeignKey(Artwork, on_delete=models.CASCADE)
    platform = models.CharField(max_length=50)  # facebook, twitter, etc.
    created_at = models.DateTimeField(auto_now_add=True)

class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    artwork = models.ForeignKey(Artwork, on_delete=models.CASCADE)
    collection_name = models.CharField(max_length=100, default='Favoris')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'artwork')

class Follow(models.Model):
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following')
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name='followers')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('follower', 'following')

class Report(models.Model):
    REPORT_TYPES = [
        ('spam', 'Spam'),
        ('offensive', 'Contenu offensant'),
        ('copyright', 'Violation de droits'),
        ('other', 'Autre'),
    ]
    reporter = models.ForeignKey(User, on_delete=models.CASCADE)
    artwork = models.ForeignKey(Artwork, on_delete=models.CASCADE, null=True, blank=True)
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, null=True, blank=True)
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    description = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

class EngagementScore(models.Model):
    artwork = models.OneToOneField(Artwork, on_delete=models.CASCADE)
    likes_count = models.IntegerField(default=0)
    comments_count = models.IntegerField(default=0)
    shares_count = models.IntegerField(default=0)
    views_count = models.IntegerField(default=0)
    total_score = models.FloatField(default=0.0)
    last_updated = models.DateTimeField(auto_now=True)
```

## Services à implémenter

### Détection de spam
```python
from transformers import pipeline

spam_detector = pipeline("text-classification", model="spam-detection-model")

def is_spam(text):
    result = spam_detector(text)
    return result[0]['label'] == 'spam' and result[0]['score'] > 0.8
```

### Calcul de popularité
```python
def calculate_engagement_score(artwork):
    # Algorithme de scoring
    likes_weight = 1.0
    comments_weight = 2.0
    shares_weight = 3.0
    views_weight = 0.1
    
    score = (
        artwork.likes_count * likes_weight +
        artwork.comments_count * comments_weight +
        artwork.shares_count * shares_weight +
        artwork.views_count * views_weight
    )
    
    # Facteur de fraîcheur (décroissance temporelle)
    days_old = (timezone.now() - artwork.created_at).days
    freshness = 1 / (1 + days_old / 7)
    
    return score * freshness
```

## Tâches à réaliser

- [ ] Créer les modèles de données
- [ ] Implémenter le système de likes/favoris
- [ ] Développer le système de commentaires
- [ ] Créer le détecteur de spam
- [ ] Implémenter la modération automatique
- [ ] Développer l'algorithme de popularité
- [ ] Créer le système de signalement
- [ ] Implémenter les notifications
- [ ] Développer les vues et templates
- [ ] Ajouter les API REST pour interactions AJAX
- [ ] Créer les tests unitaires

## Ressources

- [Django Notifications](https://django-notifications-hq.readthedocs.io/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Transformers for NLP](https://huggingface.co/docs/transformers)
