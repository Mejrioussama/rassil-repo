#!/usr/bin/env python
"""
Test script for the EmotionAnalyzer.

This script demonstrates how to use the EmotionAnalyzer on sample images.
It creates a few test images with different colors and compositions,
then analyzes them to show how the emotion detection works.

Usage:
    python test_analyzer.py [--dataset PATH_TO_DATASET] [--model PATH_TO_MODEL]
"""

import os
import sys
import argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import matplotlib.pyplot as plt
import random

# Add the project root to the Python path
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(script_dir, '..', '..'))
sys.path.insert(0, project_root)

# Import the EmotionAnalyzer
from art_emotion.emotion_analyzer import EmotionAnalyzer, EMOTION_LABELS

def create_test_images(output_dir):
    """
    Create test images with different colors and compositions.
    
    Args:
        output_dir: Directory to save the test images
    
    Returns:
        List of paths to the created images
    """
    os.makedirs(output_dir, exist_ok=True)
    image_paths = []
    
    # Create a red image (associated with anger, passion)
    red_img = Image.new('RGB', (500, 500), color='red')
    red_path = os.path.join(output_dir, 'red.jpg')
    red_img.save(red_path)
    image_paths.append(red_path)
    
    # Create a blue image (associated with calmness, sadness)
    blue_img = Image.new('RGB', (500, 500), color='blue')
    blue_path = os.path.join(output_dir, 'blue.jpg')
    blue_img.save(blue_path)
    image_paths.append(blue_path)
    
    # Create a yellow image (associated with joy, happiness)
    yellow_img = Image.new('RGB', (500, 500), color='yellow')
    yellow_path = os.path.join(output_dir, 'yellow.jpg')
    yellow_img.save(yellow_path)
    image_paths.append(yellow_path)
    
    # Create a high-contrast image (strong emotions)
    contrast_img = Image.new('RGB', (500, 500), color='white')
    draw = ImageDraw.Draw(contrast_img)
    for i in range(0, 500, 20):
        draw.rectangle([(i, 0), (i+10, 500)], fill='black')
    contrast_path = os.path.join(output_dir, 'high_contrast.jpg')
    contrast_img.save(contrast_path)
    image_paths.append(contrast_path)
    
    # Create a low-contrast, soft image (calmness)
    soft_img = Image.new('RGB', (500, 500), color=(200, 200, 220))
    for i in range(500):
        for j in range(500):
            # Add slight variations in color
            r = random.randint(190, 210)
            g = random.randint(190, 210)
            b = random.randint(210, 230)
            soft_img.putpixel((i, j), (r, g, b))
    soft_path = os.path.join(output_dir, 'soft.jpg')
    soft_img.save(soft_path)
    image_paths.append(soft_path)
    
    # Create a chaotic image (surprise, fear)
    chaotic_img = Image.new('RGB', (500, 500), color='white')
    draw = ImageDraw.Draw(chaotic_img)
    for _ in range(100):
        x1 = random.randint(0, 500)
        y1 = random.randint(0, 500)
        x2 = random.randint(0, 500)
        y2 = random.randint(0, 500)
        r = random.randint(0, 255)
        g = random.randint(0, 255)
        b = random.randint(0, 255)
        draw.line([(x1, y1), (x2, y2)], fill=(r, g, b), width=5)
    chaotic_path = os.path.join(output_dir, 'chaotic.jpg')
    chaotic_img.save(chaotic_path)
    image_paths.append(chaotic_path)
    
    # Create a dark image (fear, sadness)
    dark_img = Image.new('RGB', (500, 500), color=(30, 30, 40))
    dark_path = os.path.join(output_dir, 'dark.jpg')
    dark_img.save(dark_path)
    image_paths.append(dark_path)
    
    # Create a bright image (joy, surprise)
    bright_img = Image.new('RGB', (500, 500), color=(240, 240, 220))
    bright_path = os.path.join(output_dir, 'bright.jpg')
    bright_img.save(bright_path)
    image_paths.append(bright_path)
    
    return image_paths

def plot_emotions(image_path, emotions, output_dir):
    """
    Plot the detected emotions for an image.
    
    Args:
        image_path: Path to the image
        emotions: Dictionary of emotions and their scores
        output_dir: Directory to save the plot
    """
    # Load the image
    img = Image.open(image_path)
    
    # Create the figure
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
    
    # Display the image
    ax1.imshow(img)
    ax1.set_title(os.path.basename(image_path))
    ax1.axis('off')
    
    # Sort emotions by score
    sorted_emotions = sorted(emotions.items(), key=lambda x: x[1], reverse=True)
    labels = [e for e, _ in sorted_emotions]
    scores = [s for _, s in sorted_emotions]
    
    # Plot the emotions
    bars = ax2.barh(labels, scores, color='skyblue')
    ax2.set_xlim(0, 1)
    ax2.set_title('Detected Emotions')
    ax2.set_xlabel('Score')
    
    # Add the scores as text
    for i, (emotion, score) in enumerate(sorted_emotions):
        ax2.text(score + 0.01, i, f'{score:.2f}', va='center')
    
    # Save the plot
    plot_path = os.path.join(output_dir, f'emotions_{os.path.basename(image_path)}')
    plt.tight_layout()
    plt.savefig(plot_path)
    plt.close()
    
    return plot_path

def main():
    parser = argparse.ArgumentParser(description='Test the EmotionAnalyzer on sample images')
    parser.add_argument('--dataset', type=str, help='Path to the dataset for reference')
    parser.add_argument('--model', type=str, help='Path to a saved emotion analyzer model')
    parser.add_argument('--output-dir', type=str, default='test_output', help='Directory to save test results')
    
    args = parser.parse_args()
    
    # Create output directory
    output_dir = args.output_dir
    os.makedirs(output_dir, exist_ok=True)
    
    # Create test images
    print("Creating test images...")
    image_paths = create_test_images(output_dir)
    
    # Initialize the EmotionAnalyzer
    print("Initializing EmotionAnalyzer...")
    analyzer = EmotionAnalyzer(dataset_path=args.dataset)
    
    # Load model if provided
    if args.model and os.path.exists(args.model):
        print(f"Loading model from {args.model}...")
        analyzer.load_model(args.model)
    
    # Analyze each test image
    print("Analyzing test images...")
    results = []
    
    for image_path in image_paths:
        print(f"Analyzing {os.path.basename(image_path)}...")
        
        # Get color analysis
        color_emotions = analyzer.extract_color_features(image_path)
        print(f"  Color analysis: {', '.join([f'{e}: {s:.2f}' for e, s in list(color_emotions.items())[:3]])}")
        
        # Get composition analysis
        composition_emotions = analyzer.analyze_composition(image_path)
        print(f"  Composition analysis: {', '.join([f'{e}: {s:.2f}' for e, s in list(composition_emotions.items())[:3]])}")
        
        # Get combined analysis
        emotions = analyzer.analyze_image_for_emotions(image_path)
        print(f"  Combined analysis: {', '.join([f'{e}: {s:.2f}' for e, s in emotions.items()])}")
        
        # Plot the results
        plot_path = plot_emotions(image_path, emotions, output_dir)
        print(f"  Plot saved to {plot_path}")
        
        results.append({
            'image_path': image_path,
            'color_emotions': color_emotions,
            'composition_emotions': composition_emotions,
            'combined_emotions': emotions,
            'plot_path': plot_path
        })
    
    print(f"\nAnalysis complete. Results saved to {output_dir}")
    print(f"Analyzed {len(image_paths)} test images")

if __name__ == '__main__':
    main()