from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.db.models import ExpressionWrapper, F, FloatField
from galerie_management.models import Artwork
from .models import ArtworkEmotion, Emotion
from .emotion_analyzer import EmotionAnalyzer
import os
from django.conf import settings
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
import json
import logging
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import uuid
from django import forms

# Get a logger for this module
logger = logging.getLogger(__name__)

# Form for direct image upload
class ImageUploadForm(forms.Form):
    title = forms.CharField(max_length=100)
    description = forms.CharField(widget=forms.Textarea, required=False)
    image = forms.ImageField()

# Singleton pattern for the EmotionAnalyzer to avoid reloading the model for each request
_emotion_analyzer = None

def get_emotion_analyzer():
    """
    Get or create the EmotionAnalyzer instance.
    Uses a singleton pattern to avoid reloading the model for each request.
    
    Returns:
        EmotionAnalyzer instance
    """
    global _emotion_analyzer
    
    if _emotion_analyzer is None:
        # Check if we have a saved model
        model_path = os.path.join(settings.BASE_DIR, 'art_emotion', 'models', 'emotion_analyzer.pkl')
        dataset_path = getattr(settings, 'EMOTION_DATASET_PATH', None)
        
        logger.info(f"Initializing EmotionAnalyzer (dataset_path={dataset_path})")
        _emotion_analyzer = EmotionAnalyzer(dataset_path=dataset_path)
        
        # Try to load the saved model if it exists
        if os.path.exists(model_path):
            logger.info(f"Loading emotion analyzer model from {model_path}")
            success = _emotion_analyzer.load_model(model_path)
            if not success:
                logger.warning(f"Failed to load model from {model_path}. Using default model.")
    
    return _emotion_analyzer

@login_required
@require_POST
def analyze_artwork_emotion(request, artwork_id):
    """
    Analyze the emotions for a specific artwork.
    This view is called via AJAX from the artwork detail page.
    
    Args:
        request: HTTP request
        artwork_id: ID of the artwork to analyze
        
    Returns:
        JsonResponse with the analysis results
    """
    artwork = get_object_or_404(Artwork, id=artwork_id)
    
    image_path = os.path.join(settings.MEDIA_ROOT, artwork.image.name)

    if not os.path.exists(image_path):
        logger.error(f"Image file not found for artwork {artwork_id}: {image_path}")
        return JsonResponse({'error': 'Image file not found for this artwork.'}, status=404)

    # Get the analyzer instance
    analyzer = get_emotion_analyzer()
    
    try:
        logger.info(f"Analyzing emotions for artwork {artwork_id}: {artwork.title}")
        
        # Get color analysis for debugging
        color_emotions = analyzer.extract_color_features(image_path)
        logger.debug(f"Color analysis for artwork {artwork_id}: {color_emotions}")
        
        # Get composition analysis for debugging
        composition_emotions = analyzer.analyze_composition(image_path)
        logger.debug(f"Composition analysis for artwork {artwork_id}: {composition_emotions}")
        
        # Get the combined emotion analysis
        emotions_data = analyzer.analyze_image_for_emotions(image_path)
        logger.info(f"Emotion analysis results for artwork {artwork_id}: {emotions_data}")
        
        # Clear existing emotions for this artwork before adding new ones
        ArtworkEmotion.objects.filter(artwork=artwork).delete()

        results = []
        for emotion_name, score in emotions_data.items():
            emotion, created = Emotion.objects.get_or_create(name=emotion_name)
            ArtworkEmotion.objects.create(artwork=artwork, emotion=emotion, score=score)
            results.append({'emotion': emotion_name, 'score': round(score, 2)})
        
        # Include color and composition analysis in the response for visualization
        detailed_results = {
            'combined': [{'emotion': e, 'score': round(s, 2)} for e, s in emotions_data.items()],
            'color': [{'emotion': e, 'score': round(s, 2)} for e, s in list(color_emotions.items())[:5]],
            'composition': [{'emotion': e, 'score': round(s, 2)} for e, s in list(composition_emotions.items())[:5]]
        }
        
        return JsonResponse({
            'status': 'success', 
            'artwork_id': artwork.id, 
            'emotions': results,
            'detailed_results': detailed_results
        })

    except Exception as e:
        logger.exception(f"Error analyzing artwork {artwork_id}: {e}")
        return JsonResponse({'error': str(e)}, status=500)

def artwork_emotion_detail(request, artwork_id):
    """
    Display the emotion analysis results for a specific artwork.
    
    Args:
        request: HTTP request
        artwork_id: ID of the artwork to display
        
    Returns:
        Rendered template with the artwork and its emotions
    """
    artwork = get_object_or_404(Artwork, id=artwork_id)
    emotions = ArtworkEmotion.objects.filter(artwork=artwork).annotate(
        score_percentage=ExpressionWrapper(F('score') * 100, output_field=FloatField())
    ).order_by('-score')
    
    # Check if we have emotions for this artwork
    has_emotions = emotions.exists()
    
    context = {
        'artwork': artwork,
        'emotions': emotions,
        'has_emotions': has_emotions,
    }
    return render(request, 'art_emotion/artwork_emotion_detail.html', context)

@login_required
def upload_and_analyze(request):
    """
    Upload an image and analyze it for emotions in one step.
    
    Args:
        request: HTTP request
        
    Returns:
        Redirect to the emotion analysis results page
    """
    if request.method == 'POST':
        form = ImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                # Create a new artwork
                artwork = Artwork(
                    title=form.cleaned_data['title'],
                    description=form.cleaned_data['description'],
                    artist=request.user,  # Set the current user as the artist
                    image=form.cleaned_data['image']
                )
                artwork.save()
                
                logger.info(f"Created new artwork: {artwork.title} (ID: {artwork.id})")
                
                # Get the analyzer instance
                analyzer = get_emotion_analyzer()
                
                # Get the path to the uploaded image
                image_path = os.path.join(settings.MEDIA_ROOT, artwork.image.name)
                
                logger.info(f"Analyzing image at path: {image_path}")
                
                # Analyze the image
                emotions_data = analyzer.analyze_image_for_emotions(image_path)
                
                logger.info(f"Analysis results: {emotions_data}")
                
                # Save the emotion analysis results
                for emotion_name, score in emotions_data.items():
                    emotion, created = Emotion.objects.get_or_create(name=emotion_name)
                    ArtworkEmotion.objects.create(artwork=artwork, emotion=emotion, score=score)
                
                # Add success message
                from django.contrib import messages
                messages.success(request, "Image téléchargée et analysée avec succès!")
                
                # Redirect to the emotion analysis results page
                return redirect('art_emotion:artwork_emotion_detail', artwork_id=artwork.id)
            
            except Exception as e:
                logger.exception(f"Error analyzing uploaded artwork: {e}")
                # If analysis fails, still save the artwork but show an error message
                return render(request, 'art_emotion/upload_form.html', {
                    'form': form,
                    'error': f"Error analyzing image: {str(e)}"
                })
        else:
            # Form is not valid
            logger.warning(f"Form validation errors: {form.errors}")
    else:
        form = ImageUploadForm()
    
    return render(request, 'art_emotion/upload_form.html', {'form': form})

def emotion_gallery(request, emotion_name=None):
    """
    Display a gallery of artworks filtered by emotion.
    
    Args:
        request: HTTP request
        emotion_name: Name of the emotion to filter by (optional)
        
    Returns:
        Rendered template with the filtered artworks
    """
    # Get all available emotions
    all_emotions = Emotion.objects.all()
    
    # Create the upload form
    upload_form = ImageUploadForm()
    
    # Filter artworks by emotion if specified
    if emotion_name:
        emotion = get_object_or_404(Emotion, name=emotion_name)
        artwork_emotions = ArtworkEmotion.objects.filter(emotion=emotion).order_by('-score')
        artworks = [ae.artwork for ae in artwork_emotions]
        title = f"Artworks evoking {emotion_name}"
    else:
        # Get all artworks with emotion analysis
        artwork_ids = ArtworkEmotion.objects.values_list('artwork_id', flat=True).distinct()
        artworks = Artwork.objects.filter(id__in=artwork_ids)
        title = "All artworks with emotion analysis"
    
    context = {
        'artworks': artworks,
        'emotions': all_emotions,
        'selected_emotion': emotion_name,
        'title': title,
        'upload_form': upload_form,
    }
    return render(request, 'art_emotion/emotion_gallery.html', context)
