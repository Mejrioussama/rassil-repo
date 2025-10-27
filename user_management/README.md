# Guide de Développement - Module Gestion des Utilisateurs & Personnalisation

## Responsabilité
Gestion des utilisateurs, authentification et personnalisation de l'expérience.

## Fonctionnalités à implémenter

### 1. Authentification sécurisée
- Inscription avec validation d'email
- Connexion/Déconnexion
- Récupération de mot de passe
- Authentification à deux facteurs (2FA)
- Connexion via réseaux sociaux (OAuth)

### 2. Profils détaillés avec préférences artistiques
- Profil public/privé
- Bio et informations personnelles
- Préférences de styles artistiques
- Paramètres de confidentialité

### 3. Historique des créations et interactions
- Œuvres créées par l'utilisateur
- Œuvres likées
- Commentaires postés
- Historique de navigation

### 4. Recommandations personnalisées
- Suggestions basées sur les préférences
- Analyse du comportement utilisateur
- Profil artistique dynamique

## Structure des fichiers

```
user_management/
├── models.py          # Modèles: UserProfile, Preferences, UserActivity
├── views.py           # Vues d'authentification et profil
├── urls.py            # Routes
├── forms.py           # Formulaires d'inscription/connexion
├── services/          # Services
│   ├── auth_service.py
│   ├── profile_service.py
│   └── recommendation_service.py
├── templates/         # Templates HTML
│   └── user_management/
│       ├── register.html
│       ├── login.html
│       ├── profile.html
│       ├── edit_profile.html
│       └── preferences.html
└── static/            # CSS/JS spécifiques
    └── user_management/
```

## Modèles suggérés

```python
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    avatar = models.ImageField(upload_to='profiles/', blank=True)
    location = models.CharField(max_length=100, blank=True)
    website = models.URLField(blank=True)
    birth_date = models.DateField(null=True, blank=True)
    is_artist = models.BooleanField(default=False)
    is_public = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Profile of {self.user.username}"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

class ArtisticPreferences(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    favorite_styles = models.JSONField(default=list)  # Liste de styles
    favorite_colors = models.JSONField(default=list)  # Liste de couleurs
    preferred_themes = models.JSONField(default=list)  # Thèmes préférés
    ai_model_preference = models.CharField(max_length=50, default='dall-e')
    notification_settings = models.JSONField(default=dict)
    
class UserActivity(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    activity_type = models.CharField(max_length=50)  # created, liked, commented
    artwork_id = models.IntegerField(null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(default=dict)
    
class UserSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    session_key = models.CharField(max_length=100)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    
class TwoFactorAuth(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    is_enabled = models.BooleanField(default=False)
    secret_key = models.CharField(max_length=32)
    backup_codes = models.JSONField(default=list)
```

## Vues à implémenter

### Inscription
```python
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'user_management/register.html', {'form': form})
```

### Profil utilisateur
```python
from django.contrib.auth.decorators import login_required

@login_required
def profile_view(request, user_id):
    profile_user = get_object_or_404(User, id=user_id)
    profile = profile_user.userprofile
    artworks = Artwork.objects.filter(user=profile_user, is_public=True)
    
    context = {
        'profile_user': profile_user,
        'profile': profile,
        'artworks': artworks,
    }
    return render(request, 'user_management/profile.html', context)
```

## Tâches à réaliser

- [ ] Créer les modèles de données
- [ ] Implémenter l'inscription/connexion
- [ ] Développer la récupération de mot de passe
- [ ] Créer le système de profils
- [ ] Implémenter les préférences utilisateur
- [ ] Développer l'historique d'activité
- [ ] Créer le système de recommandations
- [ ] Implémenter 2FA (optionnel)
- [ ] Ajouter OAuth (Google, Facebook)
- [ ] Développer les vues et templates
- [ ] Créer les tests unitaires

## Ressources

- [Django Authentication](https://docs.djangoproject.com/en/4.2/topics/auth/)
- [Django Allauth](https://django-allauth.readthedocs.io/)
- [Django Crispy Forms](https://django-crispy-forms.readthedocs.io/)
