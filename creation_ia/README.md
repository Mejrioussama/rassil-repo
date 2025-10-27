# Guide de Développement - Module Création & Génération IA

## Responsabilité
Gestion de la création et génération d'œuvres d'art par intelligence artificielle.

## Fonctionnalités à implémenter

### 1. Génération d'images à partir de texte (prompt-to-image)
- Interface de saisie de prompts
- Intégration avec APIs (OpenAI DALL-E, Stability AI)
- Génération asynchrone avec Celery
- Historique des prompts

### 2. Sélection/suggestion de styles artistiques
- Base de données de styles prédéfinis
- Suggestions basées sur les préférences utilisateur
- Prévisualisation des styles

### 3. Amélioration automatique d'images
- Upscaling (augmentation de résolution)
- Colorisation d'images en noir et blanc
- Retouches automatiques (netteté, contraste)
- Suppression d'arrière-plan

### 4. Génération automatique de titres et descriptions
- Analyse de l'image avec modèles NLP
- Génération de descriptions créatives
- Suggestions de tags automatiques

## Structure des fichiers

```
creation_ia/
├── models.py          # Modèles: Artwork, Prompt, Style, GenerationJob
├── views.py           # Vues pour la création et génération
├── urls.py            # Routes de l'application
├── forms.py           # Formulaires de création
├── tasks.py           # Tâches Celery (génération asynchrone)
├── services/          # Services IA
│   ├── image_generator.py
│   ├── image_enhancer.py
│   └── description_generator.py
├── templates/         # Templates HTML
│   └── creation_ia/
│       ├── create.html
│       ├── styles.html
│       └── enhance.html
└── static/            # CSS/JS spécifiques
    └── creation_ia/
```

## Modèles suggérés

```python
from django.db import models
from django.contrib.auth.models import User

class Style(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    example_image = models.ImageField(upload_to='styles/')
    parameters = models.JSONField()  # Paramètres pour l'IA
    
class Prompt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    style = models.ForeignKey(Style, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
class Artwork(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='artworks/')
    prompt = models.ForeignKey(Prompt, on_delete=models.SET_NULL, null=True)
    style = models.ForeignKey(Style, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_public = models.BooleanField(default=True)
    
class GenerationJob(models.Model):
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('processing', 'En cours'),
        ('completed', 'Terminé'),
        ('failed', 'Échoué'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    prompt = models.ForeignKey(Prompt, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    result = models.ForeignKey(Artwork, on_delete=models.SET_NULL, null=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
```

## APIs à utiliser

### OpenAI DALL-E
```python
import openai

openai.api_key = settings.OPENAI_API_KEY
response = openai.Image.create(
    prompt="votre prompt ici",
    n=1,
    size="1024x1024"
)
```

### Stability AI
```python
import stability_sdk

api = stability_sdk.client.StabilityInference(
    key=settings.STABILITY_API_KEY
)
```

## Tâches à réaliser

- [ ] Créer les modèles de données
- [ ] Implémenter les services de génération IA
- [ ] Créer les formulaires de création
- [ ] Développer les vues et templates
- [ ] Intégrer Celery pour génération asynchrone
- [ ] Ajouter un système de file d'attente
- [ ] Implémenter le cache pour les styles
- [ ] Créer les tests unitaires

## Ressources

- [OpenAI API Documentation](https://platform.openai.com/docs)
- [Stability AI Documentation](https://platform.stability.ai/docs)
- [Hugging Face Transformers](https://huggingface.co/docs/transformers)
- [Celery Documentation](https://docs.celeryproject.org/)
