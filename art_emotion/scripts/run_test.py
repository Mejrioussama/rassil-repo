#!/usr/bin/env python
"""
Simple script to test the EmotionAnalyzer on a set of test images.

This script:
1. Creates a set of test images with different colors and patterns
2. Analyzes each image with the EmotionAnalyzer
3. Displays the results

Usage:
    python run_test.py [--output-dir PATH_TO_OUTPUT]
"""

import os
import sys
import argparse
from pathlib import Path
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw
import numpy as np
import random

# Add the project root to the Python path
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(script_dir, '..', '..'))
sys.path.insert(0, project_root)

# Import the EmotionAnalyzer
from art_emotion.emotion_analyzer import EmotionAnalyzer, EMOTION_LABELS

def create_test_images(output_dir):
    """
    Create a set of test images with different colors and patterns.
    
    Args:
        output_dir: Directory to save the test images
        
    Returns:
        List of paths to the created images
    """
    os.makedirs(output_dir, exist_ok=True)
    image_paths = []
    
    # Create solid color images
    colors = {
        'red': (255, 0, 0),
        'blue': (0, 0, 255),
        'yellow': (255, 255, 0),
        'green': (0, 128, 0),
        'purple': (128, 0, 128),
        'orange': (255, 165, 0),
        'pink': (255, 192, 203),
        'brown': (165, 42, 42),
        'black': (0, 0, 0),
        'white': (255, 255, 255),
        'gray': (128, 128, 128)
    }
    
    for color_name, rgb in colors.items():
        img = Image.new('RGB', (500, 500), color=rgb)
        path = os.path.join(output_dir, f'{color_name}.jpg')
        img.save(path)
        image_paths.append(path)
        print(f"Created {color_name} image at {path}")
    
    # Create a gradient image (red to blue)
    gradient = Image.new('RGB', (500, 500), color='black')
    for x in range(500):
        r = int(255 * (1 - x/500))
        b = int(255 * (x/500))
        for y in range(500):
            gradient.putpixel((x, y), (r, 0, b))
    gradient_path = os.path.join(output_dir, 'gradient.jpg')
    gradient.save(gradient_path)
    image_paths.append(gradient_path)
    print(f"Created gradient image at {gradient_path}")
    
    # Create a pattern image (checkerboard)
    checkerboard = Image.new('RGB', (500, 500), color='white')
    draw = ImageDraw.Draw(checkerboard)
    square_size = 50
    for i in range(0, 500, square_size*2):
        for j in range(0, 500, square_size*2):
            draw.rectangle([(i, j), (i+square_size, j+square_size)], fill='black')
            draw.rectangle([(i+square_size, j+square_size), (i+square_size*2, j+square_size*2)], fill='black')
    checkerboard_path = os.path.join(output_dir, 'checkerboard.jpg')
    checkerboard.save(checkerboard_path)
    image_paths.append(checkerboard_path)
    print(f"Created checkerboard image at {checkerboard_path}")
    
    return image_paths

def analyze_images(analyzer, image_paths):
    """
    Analyze a set of images with the EmotionAnalyzer.
    
    Args:
        analyzer: EmotionAnalyzer instance
        image_paths: List of paths to the images to analyze
        
    Returns:
        Dictionary mapping image paths to emotion scores
    """
    results = {}
    
    for image_path in image_paths:
        print(f"Analyzing {os.path.basename(image_path)}...")
        
        # Get color analysis
        color_emotions = analyzer.extract_color_features(image_path)
        print(f"  Color analysis: {', '.join([f'{e}: {s:.2f}' for e, s in list(color_emotions.items())[:3]])}")
        
        # Get composition analysis
        composition_emotions = analyzer.analyze_composition(image_path)
        print(f"  Composition analysis: {', '.join([f'{e}: {s:.2f}' for e, s in list(composition_emotions.items())[:3]])}")
        
        # Get combined emotion analysis
        emotions = analyzer.analyze_image_for_emotions(image_path)
        print(f"  Combined analysis: {', '.join([f'{e}: {s:.2f}' for e, s in emotions.items()])}")
        
        # Store results
        results[image_path] = {
            'emotions': emotions,
            'color_emotions': color_emotions,
            'composition_emotions': composition_emotions
        }
    
    return results

def plot_results(results, output_dir):
    """
    Plot the emotion analysis results.
    
    Args:
        results: Dictionary mapping image paths to emotion scores
        output_dir: Directory to save the plots
        
    Returns:
        List of paths to the created plots
    """
    plot_paths = []
    
    for image_path, data in results.items():
        image_name = os.path.basename(image_path)
        
        # Create a figure with 2 subplots
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
        
        # Display the image
        img = Image.open(image_path)
        ax1.imshow(img)
        ax1.set_title(image_name)
        ax1.axis('off')
        
        # Plot the emotions
        emotions = data['emotions']
        sorted_emotions = sorted(emotions.items(), key=lambda x: x[1], reverse=True)
        labels = [e for e, _ in sorted_emotions]
        scores = [s for _, s in sorted_emotions]
        
        colors = plt.cm.viridis(np.linspace(0, 1, len(sorted_emotions)))
        bars = ax2.barh(labels, scores, color=colors)
        ax2.set_xlim(0, 1)
        ax2.set_title('Detected Emotions')
        ax2.set_xlabel('Score')
        
        # Add the scores as text
        for i, (emotion, score) in enumerate(sorted_emotions):
            ax2.text(score + 0.01, i, f'{score:.2f}', va='center')
        
        # Save the plot
        plot_path = os.path.join(output_dir, f'emotions_{image_name}.png')
        plt.tight_layout()
        plt.savefig(plot_path)
        plt.close()
        
        plot_paths.append(plot_path)
        print(f"Created plot at {plot_path}")
    
    return plot_paths

def main():
    parser = argparse.ArgumentParser(description='Test the EmotionAnalyzer on a set of test images')
    parser.add_argument('--output-dir', type=str, default='emotion_test_output', help='Directory to save test results')
    
    args = parser.parse_args()
    
    # Create output directory
    output_dir = args.output_dir
    os.makedirs(output_dir, exist_ok=True)
    
    # Create test images
    print("Creating test images...")
    image_paths = create_test_images(output_dir)
    
    # Initialize the EmotionAnalyzer
    print("Initializing EmotionAnalyzer...")
    analyzer = EmotionAnalyzer()
    
    # Analyze the images
    print("Analyzing images...")
    results = analyze_images(analyzer, image_paths)
    
    # Plot the results
    print("Plotting results...")
    plot_paths = plot_results(results, output_dir)
    
    print(f"\nTest complete! Results saved to {output_dir}")
    print(f"Analyzed {len(image_paths)} test images")

if __name__ == '__main__':
    main()