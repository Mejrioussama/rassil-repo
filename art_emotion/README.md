# 🎨 Analyse des Émotions dans l'Art

Ce module est dédié à l'analyse des émotions évoquées par les œuvres d'art. Il utilise des modèles d'apprentissage automatique et des techniques d'analyse visuelle pour déterminer des émotions telles que la joie, la tristesse, la nostalgie, etc., à partir des images d'œuvres d'art.

## Objectifs

- Développer un modèle capable de prédire les émotions à partir d'images d'œuvres d'art.
- Intégrer ce modèle dans la plateforme Django pour analyser les œuvres existantes et nouvelles.
- Afficher les émotions détectées sur la page de détail des œuvres.

## Structure du Module

- `models.py`: Définition des modèles Django pour stocker les résultats de l'analyse émotionnelle.
- `views.py`: Logique de vue pour l'intégration de l'analyse émotionnelle.
- `urls.py`: Définition des routes URL pour ce module.
- `emotion_analyzer.py`: Contient la logique du modèle d'apprentissage automatique pour l'analyse des émotions.
- `migrations/`: Migrations de la base de données.
- `management/commands/analyze_emotions.py`: Commande Django pour analyser les émotions de toutes les œuvres.
- `scripts/prepare_dataset.py`: Script pour préparer le dataset WikiArt Emotions.

## Fonctionnalités Implémentées

### Analyse Multi-facettes des Émotions

Notre analyseur d'émotions combine trois approches complémentaires pour une détection plus précise :

1. **Analyse par Deep Learning** : Utilise des modèles pré-entraînés (ViT et ResNet) pour extraire des caractéristiques visuelles profondes et les comparer à des références émotionnelles.

2. **Analyse des Couleurs** : Extrait les couleurs dominantes de l'œuvre et les associe à des émotions selon les principes de psychologie des couleurs.

3. **Analyse de Composition** : Évalue des éléments comme le contraste, la luminosité, la densité des contours et la symétrie pour déterminer leur impact émotionnel.

### Intégration avec Dataset d'Archive

Le système peut être entraîné ou référencé avec le dataset WikiArt Emotions, qui contient des milliers d'œuvres d'art annotées avec des scores émotionnels. Cela permet d'améliorer la précision de l'analyse en se basant sur des données réelles.

### Commande Django pour l'Analyse en Lot

Une commande Django personnalisée permet d'analyser toutes les œuvres d'art en une seule opération :

```bash
python manage.py analyze_emotions --dataset=/chemin/vers/dataset --save-model=/chemin/vers/modele.pkl
```

Options disponibles :
- `--dataset` : Chemin vers le dataset d'archive pour l'entraînement/référence
- `--model` : Charger un modèle pré-entraîné
- `--save-model` : Sauvegarder le modèle après l'analyse
- `--artwork-id` : Analyser une œuvre spécifique par ID
- `--force` : Forcer la ré-analyse des œuvres déjà analysées

## Préparation du Dataset

Un script dédié permet de préparer le dataset WikiArt Emotions pour l'analyse :

```bash
python art_emotion/scripts/prepare_dataset.py --download --kaggle-username VOTRE_USERNAME --kaggle-key VOTRE_CLE
python art_emotion/scripts/prepare_dataset.py --organize --dataset-path /chemin/vers/wikiart
python art_emotion/scripts/prepare_dataset.py --create-csv --dataset-path /chemin/vers/wikiart
```

## Dépendances

Ce module s'appuie sur les bibliothèques suivantes (déjà listées dans `requirements.txt`):
- `torch` et `torchvision` : Pour les modèles de deep learning
- `transformers` : Pour les modèles ViT pré-entraînés
- `scikit-learn` : Pour les algorithmes de clustering et de classification
- `opencv-python` : Pour l'analyse d'image et de composition
- `Pillow` : Pour le traitement d'image de base
- `numpy` et `pandas` : Pour le traitement des données
- `tqdm` : Pour les barres de progression

## Dataset

Le dataset utilisé pour l'entraînement et l'évaluation du modèle est WikiArt Emotions, disponible sur Kaggle :
https://www.kaggle.com/datasets/akmittal/wikiart-emotions

Ce dataset contient environ 4,000 peintures annotées avec des scores pour 9 émotions différentes :
- Amusement (joie)
- Colère
- Admiration (surprise)
- Contentement (calme)
- Dégoût
- Excitation
- Peur
- Tristesse
- Autre (neutre)

## Utilisation Programmatique

```python
from art_emotion.emotion_analyzer import EmotionAnalyzer

# Initialiser l'analyseur avec un dataset de référence
analyzer = EmotionAnalyzer(dataset_path="/chemin/vers/dataset")

# Analyser une image
emotions = analyzer.analyze_image_for_emotions("/chemin/vers/image.jpg")
print(emotions)  # {'joy': 0.75, 'calmness': 0.15, 'surprise': 0.10}

# Sauvegarder le modèle pour une utilisation future
analyzer.save_model("/chemin/vers/modele.pkl")

# Charger un modèle pré-entraîné
analyzer = EmotionAnalyzer()
analyzer.load_model("/chemin/vers/modele.pkl")
```
