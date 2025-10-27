# 🐳 PostgreSQL avec Docker - Guide Rapide

## Prérequis

1. **Installer Docker Desktop** : https://www.docker.com/products/docker-desktop/
2. Démarrer Docker Desktop

---

## 🚀 Démarrage PostgreSQL

### Étape 1 : Créer le fichier Docker Compose

Créez un fichier `docker-compose.yml` à la racine du projet :

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:16-alpine
    container_name: galerie-postgres
    environment:
      POSTGRES_DB: galerie_db
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: root
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      timeout: 5s
      retries: 5

volumes:
  postgres_data:
```

### Étape 2 : Démarrer PostgreSQL

```powershell
# Démarrer PostgreSQL (ouvre le port 5432)
docker-compose up -d

# Vérifier que le conteneur fonctionne
docker-compose ps
```

### Étape 3 : Attendre que PostgreSQL soit prêt

```powershell
# Attendre quelques secondes
Start-Sleep -Seconds 10

# Vérifier le statut
docker-compose logs postgres
```

Vous devriez voir : `database system is ready to accept connections`

---

## 🔧 Configuration Django

### 1. Copier le fichier .env

```powershell
Copy-Item .env.example .env
```

Le fichier `.env` contient déjà :
```env
DATABASE_URL=postgresql://postgres:root@localhost:5432/galerie_db
```

### 2. Installer les dépendances

```powershell
pip install psycopg2-binary dj-database-url
```

### 3. Lancer les migrations

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

---

## 📋 Commandes Essentielles

### Démarrer PostgreSQL (Ouvrir le port)

```powershell
docker-compose up -d
```

### Arrêter PostgreSQL (Fermer le port)

```powershell
docker-compose down
```

### Voir les logs

```powershell
docker-compose logs -f postgres
```

### Se connecter à PostgreSQL

```powershell
docker exec -it galerie-postgres psql -U postgres -d galerie_db
```

### Redémarrer PostgreSQL

```powershell
docker-compose restart
```

### Supprimer tout (conteneur + données)

```powershell
docker-compose down -v
```

---

## ⚠️ Résolution Rapide

### Port 5432 déjà utilisé ?

```powershell
# Voir ce qui utilise le port
netstat -an | Select-String "5432"

# Arrêter le service PostgreSQL local si installé
Stop-Service postgresql-x64-16
```

### Base de données ne se connecte pas ?

1. Vérifiez que Docker est démarré
2. Vérifiez `.env` → `DATABASE_URL=postgresql://postgres:root@localhost:5432/galerie_db`
3. Redémarrez : `docker-compose restart`

---

## ✅ Résumé 3 Étapes

```powershell
# 1. Démarrer PostgreSQL
docker-compose up -d

# 2. Configurer Django
Copy-Item .env.example .env
pip install psycopg2-binary dj-database-url

# 3. Migrer
python manage.py migrate
python manage.py runserver
```

**C'est prêt ! 🎉**

---

## 📌 Credentials

```
User     : postgres
Password : root
Database : galerie_db
Port     : 5432

DATABASE_URL=postgresql://postgres:root@localhost:5432/galerie_db
```
