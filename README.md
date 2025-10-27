# 🎨 Galerie d'Art Générative et Interactive

Une plateforme web Django permettant de générer, partager et explorer des œuvres d'art grâce à l'intelligence artificielle.

---

##  Installation Rapide

### 1. Cloner le projet
```powershell
git clone <URL_DU_REPO>
cd galerie_project
```

### 2. Créer et activer l'environnement virtuel
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

> Si erreur de politique d'exécution :
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

### 3. Installer les dépendances
```powershell
pip install -r requirements.txt
```

### 4. Configurer l'environnement
```powershell
# Copier le fichier d'exemple
Copy-Item .env.example .env

# Éditer .env si nécessaire (clés API, base de données)
```

### 5. Configurer PostgreSQL (Recommandé)

#### Installation PostgreSQL
1. Télécharger PostgreSQL : https://www.postgresql.org/download/windows/
2. Installer avec le mot de passe : `postgres123`
3. Créer la base de données :

```sql
-- Ouvrir pgAdmin ou psql
CREATE DATABASE galerie_db;
```

#### Configuration Django
Le fichier `.env` est déjà configuré pour PostgreSQL. Vérifiez les paramètres :
```env
DB_ENGINE=django.db.backends.postgresql
DB_NAME=galerie_db
DB_USER=postgres
DB_PASSWORD=postgres123
DB_HOST=localhost
DB_PORT=5432
```

Dans `galerie_project/settings.py`, décommentez la configuration PostgreSQL (lignes 90-100).

### 6. Créer la base de données
```powershell
python manage.py migrate
```

### 7. Créer un administrateur
```powershell
# Methode 1 : Commande personnalisee (recommandee - role admin automatique)
python manage.py createadmin

# Methode 2 : Commande standard Django (puis mettre a jour le role manuellement)
python manage.py createsuperuser
```

> **Note** : La commande `createadmin` cree automatiquement un utilisateur avec le role **admin**.
> Avec `createsuperuser`, le profil aura le role admin automatiquement si l'utilisateur est superuser.

### 8. Lancer le serveur
```powershell
python manage.py runserver
```

**Application** : http://127.0.0.1:8000/  
**Admin** : http://127.0.0.1:8000/admin/

---

## 📁 Structure du Projet

```
galerie_project/
├── creation_ia/           # Module 1: Génération IA
├── galerie_management/    # Module 2: Galerie (Principal)
├── social_community/      # Module 3: Social
├── user_management/       # Module 4: Utilisateurs
├── admin_dashboard/       # Module 5: Administration
├── templates/             # Templates HTML
├── static/                # CSS, JS, Images
└── media/                 # Uploads utilisateurs
```

---

## 🔧 Configuration des APIs IA

Pour utiliser la génération d'images, configurez vos clés API dans `.env` :

```env
OPENAI_API_KEY=your-openai-key
STABILITY_API_KEY=your-stability-key
```

---

## 📚 Technologies

- **Django 4.2.7** - Framework web
- **PostgreSQL** - Base de données
- **OpenAI / Stability AI** - Génération d'images
- **Celery + Redis** - Tâches asynchrones
- **Bootstrap 5** - Interface utilisateur

---

## 👥 Organisation de l'Équipe

Chaque membre peut travailler sur un module spécifique.

📚 **Guide complet** : [TEAM_GUIDE.md](TEAM_GUIDE.md)

### Workflow Git

```powershell
# 1. Créer une branche pour votre module
git checkout -b feature/nom-module

# 2. Travailler sur votre module
# ... développer ...

# 3. Committer vos changements
git add .
git commit -m "Description des changements"

# 4. Pousser vers le dépôt
git push origin feature/nom-module

# 5. Créer une Pull Request sur GitHub/GitLab
```

---

## 🛠️ Commandes Utiles

### Environnement Virtuel

```powershell
# Activer
.\venv\Scripts\Activate.ps1

# Désactiver
deactivate
```

### Django - Migrations

```powershell
# Créer des migrations après modification des modèles
python manage.py makemigrations

# Appliquer les migrations
python manage.py migrate

# Vérifier l'état des migrations
python manage.py showmigrations
```

### Django - Serveur

```powershell
# Lancer le serveur de développement
python manage.py runserver

# Lancer sur un autre port
python manage.py runserver 8080
```

### Django - Autres

```powershell
# Créer un super-utilisateur
python manage.py createsuperuser

# Collecter les fichiers statiques
python manage.py collectstatic

# Ouvrir le shell Django
python manage.py shell

# Lancer les tests
python manage.py test

# Vérifier les problèmes
python manage.py check
```

---

## 📦 Dépendances Principales

### Framework
- **Django 4.2** - Framework web
- **Django REST Framework** - API REST

### Intelligence Artificielle
- **OpenAI** - DALL-E pour génération d'images
- **Stability AI** - Stable Diffusion
- **Transformers** (Hugging Face) - Modèles NLP
- **PyTorch** - Deep Learning
- **OpenCV** - Traitement d'images

### Base de Données
- **PostgreSQL** (recommandé) ou **SQLite** (par défaut)
- **psycopg2-binary** - Driver PostgreSQL

### Tâches Asynchrones
- **Celery** - File d'attente de tâches
- **Redis** - Broker pour Celery

### Autres
- **Pillow** - Traitement d'images
- **Django Crispy Forms** - Formulaires stylisés
- **Django Taggit** - Système de tags

---

## 🔧 Configuration

### Variables d'Environnement

Créez un fichier `.env` à la racine :

```env
# Django
SECRET_KEY=votre-cle-secrete-unique
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Base de données PostgreSQL (optionnel)
DB_NAME=galerie_db
DB_USER=postgres
DB_PASSWORD=votre_mot_de_passe
DB_HOST=localhost
DB_PORT=5432

# API Keys IA (à configurer selon vos besoins)
OPENAI_API_KEY=votre-cle-openai
STABILITY_API_KEY=votre-cle-stability
```

### Générer une SECRET_KEY

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## 🗄️ Choix de la Base de Données

### SQLite (Par défaut) ✅
- ✅ Facile à configurer
- ✅ Aucune installation requise
- ✅ Parfait pour le développement
- ❌ Limité pour la production

**Configuration** : Déjà activée par défaut dans `settings.py`

### PostgreSQL (Recommandé) ⭐
- ✅ Meilleure performance
- ✅ Support avancé des JSON
- ✅ Recherche full-text
- ✅ Adapté à la production
- ❌ Installation requise

**Guide d'installation** : [POSTGRESQL_SETUP.md](POSTGRESQL_SETUP.md)

---

## 🧪 Tests

```powershell
# Lancer tous les tests
python manage.py test

# Tester un module spécifique
python manage.py test creation_ia

# Avec coverage
pip install coverage
coverage run --source='.' manage.py test
coverage report
```

---

## ❌ Résolution de Problèmes

### "python n'est pas reconnu"
➡️ Ajoutez Python au PATH lors de l'installation

### "pip n'est pas reconnu"
➡️ Même solution, ou utilisez `python -m pip install ...`

### Erreur de politique PowerShell
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Port 8000 déjà utilisé
```powershell
python manage.py runserver 8080
```

### Erreur "ModuleNotFoundError"
```powershell
# Vérifiez que l'environnement virtuel est activé
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## 📚 Documentation Complète

- 📄 **README.md** - Ce fichier (vue d'ensemble)
- 📄 **TEAM_GUIDE.md** - Organisation de l'équipe et workflow Git
- 📄 **POSTGRESQL_SETUP.md** - Installation et configuration PostgreSQL
- 📄 **INSTALL_WINDOWS.md** - Guide d'installation détaillé pour Windows
- 📂 **Module READMEs** - Documentation technique de chaque module

---

## 🎯 Démarrage Rapide par Module

Chaque module a sa propre documentation détaillée :

1. [creation_ia/README.md](creation_ia/README.md) - Génération IA
2. [galerie_management/README.md](galerie_management/README.md) - Galerie
3. [social_community/README.md](social_community/README.md) - Social
4. [user_management/README.md](user_management/README.md) - Utilisateurs
5. [admin_dashboard/README.md](admin_dashboard/README.md) - Administration

---

## 🤝 Contribution

### Conventions de Code

- Suivez **PEP 8** pour Python
- Commentez votre code
- Écrivez des tests pour vos fonctionnalités
- Documentez vos fonctions

### Avant de Committer

- [ ] Le code fonctionne localement
- [ ] Les tests passent
- [ ] Code respecte PEP 8
- [ ] Documentation mise à jour
- [ ] Pas de clés API en dur

---

## 📞 Support

- 📖 Documentation Django : https://docs.djangoproject.com/
- 💬 Contactez l'équipe sur votre canal de communication
- 🐛 Ouvrez une issue sur GitHub

---

## 📜 Licence

Ce projet est développé dans le cadre d'un projet académique.

---

## ✨ Fonctionnalités Principales

- 🤖 **Génération IA** : Créez des œuvres uniques avec l'IA
- 🔍 **Recherche Intelligente** : Trouvez des œuvres par texte ou image
- 👥 **Communauté** : Partagez et découvrez
- 📊 **Dashboard Admin** : Statistiques et modération
- 🎨 **Personnalisation** : Recommandations adaptées

---

**Prêt à créer de l'art génératif ? Lancez-vous ! 🚀🎨**