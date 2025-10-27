#!/usr/bin/env python
"""
Simple test script for the color and composition analysis parts of the EmotionAnalyzer.
This script doesn't require downloading the ViT model.

This script:
1. Creates a set of test images with different colors and patterns
2. Analyzes each image with the EmotionAnalyzer's color and composition methods
3. Displays the results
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
from art_emotion.emotion_analyzer import EmotionAnalyzer, EMOTION_LABELS, COLOR_EMOTION_MAP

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

class SimpleEmotionAnalyzer:
    """A simplified version of the EmotionAnalyzer that only uses color and composition analysis."""
    
    def __init__(self):
        """Initialize the SimpleEmotionAnalyzer."""
        print("Initializing SimpleEmotionAnalyzer...")
    
    def extract_color_features(self, image_path):
        """
        Extract dominant colors from an image and map them to emotions.
        This is a direct copy from the EmotionAnalyzer class.
        """
        try:
            # Load image
            import cv2
            from collections import Counter
            import colorsys
            
            image = cv2.imread(image_path)
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Reshape image for KMeans
            pixels = image.reshape(-1, 3)
            
            # Apply KMeans to find dominant colors
            from sklearn.cluster import KMeans
            kmeans = KMeans(n_clusters=5)
            kmeans.fit(pixels)
            
            # Get the colors and their proportions
            colors = kmeans.cluster_centers_
            labels = kmeans.labels_
            label_counts = Counter(labels)
            
            # Calculate color proportions
            total_pixels = len(labels)
            color_proportions = [(count / total_pixels, color) for label, count in label_counts.items() 
                                for color in [colors[label]]]
            
            # Sort by proportion (highest first)
            color_proportions.sort(reverse=True)
            
            # Map colors to emotions
            emotion_scores = {}
            
            for proportion, color in color_proportions:
                # Convert RGB to HSV for better color naming
                r, g, b = color
                r, g, b = r/255.0, g/255.0, b/255.0
                h, s, v = colorsys.rgb_to_hsv(r, g, b)
                
                # Simple color naming based on HSV
                color_name = self._get_color_name(h, s, v)
                
                # Get emotion associations for this color
                if color_name in COLOR_EMOTION_MAP:
                    for emotion, score in COLOR_EMOTION_MAP[color_name].items():
                        # Weight the emotion by color proportion and score
                        weighted_score = proportion * score
                        if emotion in emotion_scores:
                            emotion_scores[emotion] += weighted_score
                        else:
                            emotion_scores[emotion] = weighted_score
            
            # Normalize scores
            if emotion_scores:
                total = sum(emotion_scores.values())
                emotion_scores = {e: s/total for e, s in emotion_scores.items()}
            
            return emotion_scores
            
        except Exception as e:
            print(f"Error in color analysis for {image_path}: {e}")
            return {}
    
    def _get_color_name(self, h, s, v):
        """
        Convert HSV values to color name.
        This is a direct copy from the EmotionAnalyzer class.
        """
        # Convert hue to degrees (0-360)
        h_deg = h * 360
        
        # Handle grayscale colors
        if s < 0.15:
            if v < 0.15:
                return "black"
            elif v > 0.85:
                return "white"
            else:
                return "gray"
        
        # For colored pixels
        if h_deg < 30 or h_deg >= 330:
            return "red"
        elif h_deg < 90:
            return "yellow"
        elif h_deg < 150:
            return "green"
        elif h_deg < 210:
            return "blue"
        elif h_deg < 270:
            return "purple"
        else:
            return "pink"
    
    def analyze_composition(self, image_path):
        """
        Analyze image composition for emotional cues.
        This is a direct copy from the EmotionAnalyzer class.
        """
        try:
            import cv2
            
            # Load image
            image = cv2.imread(image_path)
            if image is None:
                return {}
                
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            
            # Image dimensions
            height, width = gray.shape
            
            # Calculate contrast (standard deviation of pixel values)
            contrast = np.std(gray)
            
            # Calculate brightness (mean pixel value)
            brightness = np.mean(gray)
            
            # Calculate edge density (using Canny edge detector)
            edges = cv2.Canny(gray, 100, 200)
            edge_density = np.sum(edges > 0) / (height * width)
            
            # Calculate symmetry
            left_half = gray[:, :width//2]
            right_half = cv2.flip(gray[:, width//2:], 1)
            # Ensure both halves have the same shape
            min_width = min(left_half.shape[1], right_half.shape[1])
            symmetry = np.mean(np.abs(left_half[:, :min_width] - right_half[:, :min_width]))
            # Normalize and invert (higher value = more symmetric)
            symmetry = 1 - (symmetry / 255)
            
            # Map composition features to emotions
            composition_emotions = {}
            
            # High contrast often evokes strong emotions
            if contrast > 60:
                composition_emotions["anger"] = 0.3
                composition_emotions["surprise"] = 0.3
            else:
                composition_emotions["calmness"] = 0.3
                composition_emotions["nostalgia"] = 0.2
            
            # Brightness affects mood
            if brightness > 180:
                composition_emotions["joy"] = 0.3
                composition_emotions["surprise"] = 0.2
            elif brightness < 80:
                composition_emotions["fear"] = 0.3
                composition_emotions["sadness"] = 0.3
            
            # Edge density relates to complexity and energy
            if edge_density > 0.1:
                composition_emotions["anger"] = composition_emotions.get("anger", 0) + 0.2
                composition_emotions["surprise"] = composition_emotions.get("surprise", 0) + 0.2
            else:
                composition_emotions["calmness"] = composition_emotions.get("calmness", 0) + 0.2
            
            # Symmetry often relates to harmony and balance
            if symmetry > 0.8:
                composition_emotions["calmness"] = composition_emotions.get("calmness", 0) + 0.3
            
            # Normalize scores
            total = sum(composition_emotions.values())
            if total > 0:
                composition_emotions = {e: s/total for e, s in composition_emotions.items()}
            
            return composition_emotions
            
        except Exception as e:
            print(f"Error in composition analysis for {image_path}: {e}")
            return {}
    
    def analyze_image_for_emotions(self, image_path):
        """
        Analyzes an image and returns a dictionary of detected emotions and their scores.
        Combines color analysis and composition analysis.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary mapping emotions to scores
        """
        if not os.path.exists(image_path):
            print(f"Error: Image not found at {image_path}")
            return {}

        try:
            # Get color-based emotion scores
            color_emotion_scores = self.extract_color_features(image_path)
            
            # Get composition-based emotion scores
            composition_emotion_scores = self.analyze_composition(image_path)
            
            # Combine scores (weighted average)
            combined_scores = {}
            
            # Weights for each analysis type
            weights = {
                'color': 0.7,
                'composition': 0.3
            }
            
            # Combine all emotions from all analyses
            all_emotions = set(list(color_emotion_scores.keys()) + 
                              list(composition_emotion_scores.keys()))
            
            for emotion in all_emotions:
                # Get scores from each analysis (default to 0 if not present)
                color_score = color_emotion_scores.get(emotion, 0)
                comp_score = composition_emotion_scores.get(emotion, 0)
                
                # Weighted average
                combined_scores[emotion] = (
                    color_score * weights['color'] +
                    comp_score * weights['composition']
                )
            
            # Normalize combined scores
            total = sum(combined_scores.values())
            if total > 0:
                combined_scores = {e: s/total for e, s in combined_scores.items()}
            
            # Filter to only include our predefined emotion labels
            filtered_scores = {e: s for e, s in combined_scores.items() if e in EMOTION_LABELS}
            
            # If we filtered out all emotions, use the original EMOTION_LABELS
            if not filtered_scores:
                filtered_scores = {e: combined_scores.get(e, 0) for e in EMOTION_LABELS}
                # Normalize again
                total = sum(filtered_scores.values())
                if total > 0:
                    filtered_scores = {e: s/total for e, s in filtered_scores.items()}
            
            # Sort by score and take top emotions
            sorted_emotions = sorted(filtered_scores.items(), key=lambda item: item[1], reverse=True)
            
            # Return top 3 emotions with their scores
            return {emotion: score for emotion, score in sorted_emotions[:3]}
            
        except Exception as e:
            print(f"Error analyzing image {image_path}: {e}")
            return {}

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
    
    # Initialize the SimpleEmotionAnalyzer
    analyzer = SimpleEmotionAnalyzer()
    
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