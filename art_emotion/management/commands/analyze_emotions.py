import os
import argparse
from django.core.management.base import BaseCommand
from django.conf import settings
from galerie_management.models import Artwork
from art_emotion.models import Emotion, ArtworkEmotion
from art_emotion.emotion_analyzer import EmotionAnalyzer

class Command(BaseCommand):
    help = 'Analyzes emotions for all artworks in the database using the EmotionAnalyzer model.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dataset',
            type=str,
            help='Path to the archive dataset for emotion analysis training/reference',
        )
        parser.add_argument(
            '--model',
            type=str,
            help='Path to a saved emotion analyzer model file',
        )
        parser.add_argument(
            '--save-model',
            type=str,
            help='Path to save the trained emotion analyzer model',
        )
        parser.add_argument(
            '--artwork-id',
            type=int,
            help='Analyze a specific artwork by ID',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force re-analysis of artworks that already have emotion data',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting emotion analysis for artworks...'))
        
        # Initialize the emotion analyzer with dataset if provided
        dataset_path = options.get('dataset')
        model_path = options.get('model')
        save_model_path = options.get('save_model')
        specific_artwork_id = options.get('artwork_id')
        force_reanalysis = options.get('force', False)
        
        # Initialize the analyzer
        if dataset_path:
            self.stdout.write(f"Initializing EmotionAnalyzer with dataset: {dataset_path}")
            analyzer = EmotionAnalyzer(dataset_path=dataset_path)
        else:
            analyzer = EmotionAnalyzer()
        
        # Load pre-trained model if provided
        if model_path:
            self.stdout.write(f"Loading emotion analyzer model from: {model_path}")
            success = analyzer.load_model(model_path)
            if not success:
                self.stdout.write(self.style.ERROR(f"Failed to load model from {model_path}. Continuing with default model."))
        
        # Get artworks to analyze
        if specific_artwork_id:
            artworks = Artwork.objects.filter(id=specific_artwork_id)
            if not artworks.exists():
                self.stdout.write(self.style.ERROR(f"Artwork with ID {specific_artwork_id} not found."))
                return
            self.stdout.write(f"Analyzing specific artwork with ID: {specific_artwork_id}")
        else:
            artworks = Artwork.objects.all()
        
        total_artworks = artworks.count()
        analyzed_count = 0
        skipped_count = 0

        for artwork in artworks:
            image_path = os.path.join(settings.MEDIA_ROOT, artwork.image.name)
            
            if not os.path.exists(image_path):
                self.stdout.write(self.style.WARNING(f"Skipping artwork '{artwork.title}' (ID: {artwork.id}): Image file not found at {image_path}"))
                continue
            
            # Check if artwork already has emotion data
            if not force_reanalysis and ArtworkEmotion.objects.filter(artwork=artwork).exists():
                self.stdout.write(f"Skipping artwork '{artwork.title}' (ID: {artwork.id}): Already has emotion data (use --force to reanalyze)")
                skipped_count += 1
                continue

            self.stdout.write(f"Analyzing emotions for artwork: '{artwork.title}' (ID: {artwork.id})")
            
            try:
                # Perform detailed analysis
                emotions_data = analyzer.analyze_image_for_emotions(image_path)
                
                # Get color analysis for debugging
                color_emotions = analyzer.extract_color_features(image_path)
                composition_emotions = analyzer.analyze_composition(image_path)
                
                self.stdout.write(f"  Color analysis: {', '.join([f'{e}: {s:.2f}' for e, s in list(color_emotions.items())[:3]])}")
                self.stdout.write(f"  Composition analysis: {', '.join([f'{e}: {s:.2f}' for e, s in list(composition_emotions.items())[:3]])}")
                
                # Clear existing emotions for this artwork before adding new ones
                ArtworkEmotion.objects.filter(artwork=artwork).delete()

                for emotion_name, score in emotions_data.items():
                    emotion, created = Emotion.objects.get_or_create(name=emotion_name)
                    ArtworkEmotion.objects.create(artwork=artwork, emotion=emotion, score=score)
                    self.stdout.write(f"  - Detected: {emotion_name} (Score: {score:.2f})")
                
                analyzed_count += 1

            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error analyzing artwork '{artwork.title}' (ID: {artwork.id}): {e}"))
        
        # Save the model if requested
        if save_model_path:
            self.stdout.write(f"Saving emotion analyzer model to: {save_model_path}")
            analyzer.save_model(save_model_path)
        
        self.stdout.write(self.style.SUCCESS(
            f'Successfully analyzed emotions for {analyzed_count}/{total_artworks} artworks. '
            f'Skipped {skipped_count} artworks that already had emotion data.'
        ))
