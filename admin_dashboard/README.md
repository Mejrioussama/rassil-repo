# Guide de Développement - Module Administration & Tableau de Bord

## Responsabilité
Gestion administrative, statistiques et monitoring de la plateforme.

## Fonctionnalités à implémenter

### 1. Gestion des utilisateurs, contenus et signalements
- CRUD utilisateurs
- Gestion des œuvres (validation, suppression)
- Traitement des signalements
- Modération des commentaires

### 2. Tableau de bord avec statistiques globales
- Statistiques d'utilisation IA
- Nombre d'œuvres créées (par jour/semaine/mois)
- Activité sociale (likes, commentaires, partages)
- Statistiques utilisateurs (nouveaux, actifs)

### 3. Détection d'anomalies
- Pics de spam détectés
- Comportements suspects
- Utilisation anormale de l'API
- Alertes système

### 4. Analyse des tendances artistiques
- Styles populaires
- Tendances de couleurs
- Thèmes émergents
- Analyse prédictive

## Structure des fichiers

```
admin_dashboard/
├── models.py          # Modèles: AdminLog, SystemAlert, Statistics
├── views.py           # Vues d'administration
├── urls.py            # Routes
├── forms.py           # Formulaires admin
├── services/          # Services
│   ├── statistics_service.py
│   ├── anomaly_detector.py
│   └── trend_analyzer.py
├── templates/         # Templates HTML
│   └── admin_dashboard/
│       ├── dashboard.html
│       ├── statistics.html
│       ├── users_management.html
│       ├── reports.html
│       └── trends.html
└── static/            # CSS/JS spécifiques (charts, etc.)
    └── admin_dashboard/
```

## Modèles suggérés

```python
from django.db import models
from django.contrib.auth.models import User

class AdminLog(models.Model):
    ACTION_CHOICES = [
        ('user_ban', 'Bannissement utilisateur'),
        ('artwork_delete', 'Suppression œuvre'),
        ('comment_moderate', 'Modération commentaire'),
        ('report_resolve', 'Résolution signalement'),
    ]
    admin_user = models.ForeignKey(User, on_delete=models.CASCADE)
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    target_type = models.CharField(max_length=50)  # User, Artwork, Comment
    target_id = models.IntegerField()
    reason = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
class SystemAlert(models.Model):
    SEVERITY_CHOICES = [
        ('low', 'Faible'),
        ('medium', 'Moyen'),
        ('high', 'Élevé'),
        ('critical', 'Critique'),
    ]
    alert_type = models.CharField(max_length=50)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    message = models.TextField()
    is_resolved = models.BooleanField(default=False)
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True)
    
class DailyStatistics(models.Model):
    date = models.DateField(unique=True)
    new_users = models.IntegerField(default=0)
    active_users = models.IntegerField(default=0)
    artworks_created = models.IntegerField(default=0)
    ai_generations = models.IntegerField(default=0)
    total_likes = models.IntegerField(default=0)
    total_comments = models.IntegerField(default=0)
    total_shares = models.IntegerField(default=0)
    api_calls = models.IntegerField(default=0)
    storage_used_mb = models.FloatField(default=0.0)
    
class TrendData(models.Model):
    date = models.DateField()
    style_name = models.CharField(max_length=100)
    popularity_score = models.FloatField()
    artwork_count = models.IntegerField(default=0)
    dominant_colors = models.JSONField(default=list)
    
class PerformanceMetrics(models.Model):
    timestamp = models.DateTimeField(auto_now_add=True)
    avg_response_time = models.FloatField()  # en ms
    api_success_rate = models.FloatField()  # pourcentage
    database_queries_count = models.IntegerField()
    cache_hit_rate = models.FloatField()
    active_sessions = models.IntegerField()
```

## Vues à implémenter

### Dashboard principal
```python
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Avg
from datetime import timedelta
from django.utils import timezone

@staff_member_required
def dashboard_home(request):
    today = timezone.now().date()
    last_30_days = today - timedelta(days=30)
    
    # Statistiques générales
    stats = {
        'total_users': User.objects.count(),
        'total_artworks': Artwork.objects.count(),
        'total_generations': GenerationJob.objects.filter(status='completed').count(),
        'active_users_30d': User.objects.filter(last_login__gte=last_30_days).count(),
        'new_users_30d': User.objects.filter(date_joined__gte=last_30_days).count(),
    }
    
    # Activité récente
    recent_artworks = Artwork.objects.order_by('-created_at')[:10]
    recent_reports = Report.objects.filter(is_resolved=False).order_by('-created_at')[:10]
    
    # Alertes système
    alerts = SystemAlert.objects.filter(is_resolved=False, severity__in=['high', 'critical'])
    
    context = {
        'stats': stats,
        'recent_artworks': recent_artworks,
        'recent_reports': recent_reports,
        'alerts': alerts,
    }
    return render(request, 'admin_dashboard/dashboard.html', context)
```

### Service de détection d'anomalies
```python
def detect_spam_spike():
    """Détecte les pics de spam"""
    today = timezone.now().date()
    spam_count_today = Comment.objects.filter(
        created_at__date=today,
        is_spam=True
    ).count()
    
    avg_spam_last_7_days = Comment.objects.filter(
        created_at__gte=today - timedelta(days=7),
        is_spam=True
    ).count() / 7
    
    # Alerte si 3x la moyenne
    if spam_count_today > avg_spam_last_7_days * 3:
        SystemAlert.objects.create(
            alert_type='spam_spike',
            severity='high',
            message=f"Pic de spam détecté: {spam_count_today} vs moyenne {avg_spam_last_7_days:.1f}"
        )
```

## Graphiques et visualisations

Utiliser **Chart.js** pour les graphiques :

```html
<canvas id="usersChart"></canvas>
<script>
const ctx = document.getElementById('usersChart').getContext('2d');
const chart = new Chart(ctx, {
    type: 'line',
    data: {
        labels: {{ dates|safe }},
        datasets: [{
            label: 'Nouveaux utilisateurs',
            data: {{ new_users|safe }},
            borderColor: 'rgb(75, 192, 192)',
        }]
    }
});
</script>
```

## Tâches à réaliser

- [ ] Créer les modèles de données
- [ ] Développer le dashboard principal
- [ ] Implémenter les statistiques
- [ ] Créer le système d'alertes
- [ ] Développer la gestion des utilisateurs
- [ ] Implémenter la modération de contenu
- [ ] Créer l'analyse de tendances
- [ ] Développer le détecteur d'anomalies
- [ ] Intégrer Chart.js pour visualisations
- [ ] Créer les exports de données (CSV, PDF)
- [ ] Implémenter les permissions admin
- [ ] Créer les tests unitaires

## Ressources

- [Django Admin](https://docs.djangoproject.com/en/4.2/ref/contrib/admin/)
- [Chart.js](https://www.chartjs.org/)
- [Django Debug Toolbar](https://django-debug-toolbar.readthedocs.io/)
- [Django Silk (Profiling)](https://github.com/jazzband/django-silk)
