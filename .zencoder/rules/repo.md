---
description: Repository Information Overview
alwaysApply: true
---

# Galerie IA Art Platform Information

## Summary
A Django-based art gallery platform with AI-powered features including art emotion analysis, image generation, and social community features. The platform allows users to upload, analyze, and share artwork with emotion detection capabilities.

## Structure
- **art_emotion/**: Emotion analysis module for artwork using deep learning, color, and composition analysis
- **creation_ia/**: AI-powered image generation module
- **galerie/**: Core gallery functionality for artwork display and management
- **galerie_management/**: Administration tools for gallery content
- **galerie_project/**: Main Django project settings and configuration
- **social_community/**: Social features including sharing and commenting
- **user_management/**: User authentication and profile management
- **templates/**: HTML templates organized by app
- **static/**: CSS, JavaScript, and static assets
- **media/**: User-uploaded content and images

## Language & Runtime
**Language**: Python 3.10
**Framework**: Django 4.2.7
**Package Manager**: pip
**Database**: PostgreSQL

## Dependencies
**Main Dependencies**:
- Django 4.2.7 - Web framework
- PyTorch/TorchVision - Deep learning for emotion analysis
- Transformers - Pre-trained vision models (ViT)
- OpenAI - AI image generation
- scikit-learn - Machine learning utilities
- OpenCV - Image processing
- Celery - Background task processing

**Development Dependencies**:
- pytest - Testing framework
- coverage - Test coverage
- django-debug-toolbar - Development debugging

## Build & Installation
```bash
# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup database
python manage.py migrate

# Run development server
python manage.py runserver
```

## Docker
**Configuration**: Docker Compose setup for multi-container deployment
**Services**: Web, PostgreSQL, Redis, Celery

## Art Emotion Analysis Module
**Approach**: Three-pronged analysis combining:
1. Deep learning (ViT and ResNet models)
2. Color psychology analysis
3. Composition analysis (contrast, brightness, symmetry)

**Features**:
- Extracts dominant colors and maps to emotions
- Analyzes composition elements for emotional impact
- Combines analyses for comprehensive emotion detection
- Supports batch processing of gallery artworks

**Testing**:
- Comprehensive test suite with synthetic test images
- Performance benchmarking
- Evaluation against reference datasets
- HTML report generation for visual inspection

## Integration
The emotion analyzer is integrated with the Django gallery through:
- Database models for storing emotion data
- Views for analyzing and displaying results
- Templates for visualizing emotion scores
- Management commands for batch processing

## Testing Tools
**Test Scripts**:
- `run_test.py`: Creates test images and runs full emotion analysis
- `simple_test.py`: Lightweight testing without deep learning models
- `test_emotion_analyzer.py`: Unit tests for the emotion analyzer

**Test Data**:
- Synthetic color images (red, blue, green, etc.)
- Gradient and pattern images
- Reference artwork dataset in `archive/` directory

## Usage Commands
```bash
# Run emotion analysis on all artworks
python manage.py analyze_emotions

# Run emotion analysis on specific artwork
python manage.py analyze_emotions --artwork-id 1

# Run simple test (without deep learning)
python art_emotion/scripts/simple_test.py

# Run full test suite
python art_emotion/scripts/run_test.py
```