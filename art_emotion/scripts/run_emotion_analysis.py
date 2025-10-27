#!/usr/bin/env python
"""
Script to run emotion analysis on all artworks in the gallery.

This script:
1. Loads all artworks from the database
2. Analyzes each artwork for emotions
3. Saves the results to the database
4. Generates a report of the analysis

Usage:
    python run_emotion_analysis.py [--dataset PATH_TO_DATASET] [--model PATH_TO_MODEL] [--save-model PATH_TO_SAVE]
"""

import os
import sys
import argparse
import time
import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from tqdm import tqdm

# Add the project root to the Python path
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(script_dir, '..', '..'))
sys.path.insert(0, project_root)

# Set up Django environment
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'galerie_project.settings')
django.setup()

# Import Django models and EmotionAnalyzer
from galerie_management.models import Artwork
from art_emotion.models import Emotion, ArtworkEmotion
from art_emotion.emotion_analyzer import EmotionAnalyzer
from django.conf import settings

def analyze_artworks(analyzer, artworks, force=False):
    """
    Analyze emotions for a list of artworks.
    
    Args:
        analyzer: EmotionAnalyzer instance
        artworks: List of Artwork objects
        force: Whether to force re-analysis of artworks that already have emotion data
    
    Returns:
        Dictionary with analysis results
    """
    results = {
        'analyzed': [],
        'skipped': [],
        'failed': []
    }
    
    for artwork in tqdm(artworks, desc="Analyzing artworks"):
        # Check if artwork already has emotion data
        if not force and ArtworkEmotion.objects.filter(artwork=artwork).exists():
            print(f"Skipping artwork '{artwork.title}' (ID: {artwork.id}): Already has emotion data")
            results['skipped'].append({
                'id': artwork.id,
                'title': artwork.title,
                'reason': 'Already has emotion data'
            })
            continue
        
        # Get the image path
        image_path = os.path.join(settings.MEDIA_ROOT, artwork.image.name)
        
        if not os.path.exists(image_path):
            print(f"Skipping artwork '{artwork.title}' (ID: {artwork.id}): Image file not found at {image_path}")
            results['failed'].append({
                'id': artwork.id,
                'title': artwork.title,
                'reason': 'Image file not found'
            })
            continue
        
        try:
            print(f"Analyzing emotions for artwork: '{artwork.title}' (ID: {artwork.id})")
            
            # Get color analysis
            color_emotions = analyzer.extract_color_features(image_path)
            print(f"  Color analysis: {', '.join([f'{e}: {s:.2f}' for e, s in list(color_emotions.items())[:3]])}")
            
            # Get composition analysis
            composition_emotions = analyzer.analyze_composition(image_path)
            print(f"  Composition analysis: {', '.join([f'{e}: {s:.2f}' for e, s in list(composition_emotions.items())[:3]])}")
            
            # Get combined emotion analysis
            emotions_data = analyzer.analyze_image_for_emotions(image_path)
            print(f"  Combined analysis: {', '.join([f'{e}: {s:.2f}' for e, s in emotions_data.items()])}")
            
            # Clear existing emotions for this artwork before adding new ones
            ArtworkEmotion.objects.filter(artwork=artwork).delete()
            
            # Save emotions to database
            for emotion_name, score in emotions_data.items():
                emotion, created = Emotion.objects.get_or_create(name=emotion_name)
                ArtworkEmotion.objects.create(artwork=artwork, emotion=emotion, score=score)
            
            # Store results
            results['analyzed'].append({
                'id': artwork.id,
                'title': artwork.title,
                'emotions': emotions_data,
                'color_emotions': color_emotions,
                'composition_emotions': composition_emotions
            })
            
        except Exception as e:
            print(f"Error analyzing artwork '{artwork.title}' (ID: {artwork.id}): {e}")
            results['failed'].append({
                'id': artwork.id,
                'title': artwork.title,
                'reason': str(e)
            })
    
    return results

def generate_report(results, output_dir):
    """
    Generate a report of the emotion analysis results.
    
    Args:
        results: Dictionary with analysis results
        output_dir: Directory to save the report
    
    Returns:
        Path to the report file
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # Create a summary report
    report_path = os.path.join(output_dir, 'emotion_analysis_report.html')
    
    # Create HTML content
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Emotion Analysis Report</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                margin: 20px;
                line-height: 1.6;
            }
            h1, h2, h3 {
                color: #333;
            }
            .section {
                margin-bottom: 30px;
                padding: 20px;
                border: 1px solid #ddd;
                border-radius: 5px;
            }
            .artwork-item {
                margin-bottom: 20px;
                padding: 15px;
                border: 1px solid #ddd;
                border-radius: 5px;
            }
            .emotion-bar {
                height: 25px;
                background-color: #f0f0f0;
                border-radius: 3px;
                margin-bottom: 5px;
                position: relative;
            }
            .emotion-bar-fill {
                height: 100%;
                border-radius: 3px;
                transition: width 1s ease-in-out;
            }
            .emotion-bar-label {
                position: absolute;
                left: 10px;
                top: 50%;
                transform: translateY(-50%);
                color: #fff;
                font-weight: bold;
                text-shadow: 1px 1px 2px rgba(0,0,0,0.5);
            }
            .emotion-bar-score {
                position: absolute;
                right: 10px;
                top: 50%;
                transform: translateY(-50%);
                color: #fff;
                font-weight: bold;
                text-shadow: 1px 1px 2px rgba(0,0,0,0.5);
            }
            .emotion-joy { background-color: #FFC107; }
            .emotion-sadness { background-color: #17A2B8; }
            .emotion-anger { background-color: #DC3545; }
            .emotion-surprise { background-color: #28A745; }
            .emotion-fear { background-color: #6C757D; }
            .emotion-disgust { background-color: #343A40; }
            .emotion-neutral { background-color: #6C757D; }
            .emotion-nostalgia { background-color: #6F42C1; }
            .emotion-calmness { background-color: #007BFF; }
            table {
                border-collapse: collapse;
                width: 100%;
            }
            th, td {
                border: 1px solid #ddd;
                padding: 8px;
                text-align: left;
            }
            th {
                background-color: #f2f2f2;
            }
            tr:nth-child(even) {
                background-color: #f9f9f9;
            }
        </style>
    </head>
    <body>
        <h1>Emotion Analysis Report</h1>
        <p>Generated on: """ + time.strftime("%Y-%m-%d %H:%M:%S") + """</p>
        
        <div class="section">
            <h2>Summary</h2>
            <p>Total artworks: """ + str(len(results['analyzed']) + len(results['skipped']) + len(results['failed'])) + """</p>
            <p>Analyzed: """ + str(len(results['analyzed'])) + """</p>
            <p>Skipped: """ + str(len(results['skipped'])) + """</p>
            <p>Failed: """ + str(len(results['failed'])) + """</p>
        </div>
        
        <div class="section">
            <h2>Analyzed Artworks</h2>
    """
    
    # Add analyzed artworks
    for artwork in results['analyzed']:
        html += f"""
            <div class="artwork-item">
                <h3>{artwork['title']} (ID: {artwork['id']})</h3>
                <h4>Emotions:</h4>
        """
        
        # Add emotion bars
        for emotion, score in sorted(artwork['emotions'].items(), key=lambda x: x[1], reverse=True):
            html += f"""
                <div class="emotion-bar">
                    <div class="emotion-bar-fill emotion-{emotion}" style="width: {score * 100}%">
                        <span class="emotion-bar-label">{emotion.capitalize()}</span>
                        <span class="emotion-bar-score">{score:.2f}</span>
                    </div>
                </div>
            """
        
        html += """
            </div>
        """
    
    html += """
        </div>
        
        <div class="section">
            <h2>Skipped Artworks</h2>
            <table>
                <tr>
                    <th>ID</th>
                    <th>Title</th>
                    <th>Reason</th>
                </tr>
    """
    
    # Add skipped artworks
    for artwork in results['skipped']:
        html += f"""
                <tr>
                    <td>{artwork['id']}</td>
                    <td>{artwork['title']}</td>
                    <td>{artwork['reason']}</td>
                </tr>
        """
    
    html += """
            </table>
        </div>
        
        <div class="section">
            <h2>Failed Artworks</h2>
            <table>
                <tr>
                    <th>ID</th>
                    <th>Title</th>
                    <th>Reason</th>
                </tr>
    """
    
    # Add failed artworks
    for artwork in results['failed']:
        html += f"""
                <tr>
                    <td>{artwork['id']}</td>
                    <td>{artwork['title']}</td>
                    <td>{artwork['reason']}</td>
                </tr>
        """
    
    html += """
            </table>
        </div>
    </body>
    </html>
    """
    
    # Write HTML to file
    with open(report_path, 'w') as f:
        f.write(html)
    
    # Save results as JSON
    json_path = os.path.join(output_dir, 'emotion_analysis_results.json')
    with open(json_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    return report_path, json_path

def main():
    parser = argparse.ArgumentParser(description='Run emotion analysis on all artworks in the gallery')
    parser.add_argument('--dataset', type=str, help='Path to the dataset for reference')
    parser.add_argument('--model', type=str, help='Path to a saved emotion analyzer model')
    parser.add_argument('--save-model', type=str, help='Path to save the trained emotion analyzer model')
    parser.add_argument('--output-dir', type=str, default='emotion_analysis_output', help='Directory to save analysis results')
    parser.add_argument('--force', action='store_true', help='Force re-analysis of artworks that already have emotion data')
    parser.add_argument('--artwork-id', type=int, help='Analyze a specific artwork by ID')
    
    args = parser.parse_args()
    
    # Create output directory
    output_dir = args.output_dir
    os.makedirs(output_dir, exist_ok=True)
    
    # Initialize the EmotionAnalyzer
    print("Initializing EmotionAnalyzer...")
    analyzer = EmotionAnalyzer(dataset_path=args.dataset)
    
    # Load model if provided
    if args.model and os.path.exists(args.model):
        print(f"Loading model from {args.model}...")
        analyzer.load_model(args.model)
    
    # Get artworks to analyze
    if args.artwork_id:
        artworks = Artwork.objects.filter(id=args.artwork_id)
        if not artworks.exists():
            print(f"Error: Artwork with ID {args.artwork_id} not found.")
            return
        print(f"Analyzing specific artwork with ID: {args.artwork_id}")
    else:
        artworks = Artwork.objects.all()
        print(f"Found {artworks.count()} artworks to analyze")
    
    # Analyze artworks
    results = analyze_artworks(analyzer, artworks, force=args.force)
    
    # Generate report
    report_path, json_path = generate_report(results, output_dir)
    
    # Save the model if requested
    if args.save_model:
        print(f"Saving emotion analyzer model to: {args.save_model}")
        analyzer.save_model(args.save_model)
    
    print(f"\nAnalysis complete!")
    print(f"Analyzed: {len(results['analyzed'])} artworks")
    print(f"Skipped: {len(results['skipped'])} artworks")
    print(f"Failed: {len(results['failed'])} artworks")
    print(f"Report saved to: {report_path}")
    print(f"Results saved to: {json_path}")

if __name__ == '__main__':
    main()