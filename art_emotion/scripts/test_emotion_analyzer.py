#!/usr/bin/env python
"""
Comprehensive test script for the EmotionAnalyzer.

This script tests all aspects of the EmotionAnalyzer:
1. Basic functionality with test images
2. Color analysis
3. Composition analysis
4. Combined analysis
5. Model saving and loading
6. Performance benchmarking

Usage:
    python test_emotion_analyzer.py [--dataset PATH_TO_DATASET] [--model PATH_TO_MODEL] [--output-dir PATH_TO_OUTPUT]
"""

import os
import sys
import argparse
import time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import matplotlib.pyplot as plt
import random
import torch
import cv2
import json
from tqdm import tqdm

# Add the project root to the Python path
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(script_dir, '..', '..'))
sys.path.insert(0, project_root)

# Import the EmotionAnalyzer
from art_emotion.emotion_analyzer import EmotionAnalyzer, EMOTION_LABELS

def create_test_images(output_dir):
    """
    Create a diverse set of test images with different colors, compositions, and patterns.
    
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
    
    # Create gradient images
    # Horizontal gradient (red to blue)
    gradient_h = Image.new('RGB', (500, 500), color='black')
    for x in range(500):
        r = int(255 * (1 - x/500))
        b = int(255 * (x/500))
        for y in range(500):
            gradient_h.putpixel((x, y), (r, 0, b))
    gradient_h_path = os.path.join(output_dir, 'gradient_horizontal.jpg')
    gradient_h.save(gradient_h_path)
    image_paths.append(gradient_h_path)
    print(f"Created horizontal gradient image at {gradient_h_path}")
    
    # Vertical gradient (yellow to green)
    gradient_v = Image.new('RGB', (500, 500), color='black')
    for y in range(500):
        r = int(255 * (1 - y/500))
        g = 128
        for x in range(500):
            gradient_v.putpixel((x, y), (r, g, 0))
    gradient_v_path = os.path.join(output_dir, 'gradient_vertical.jpg')
    gradient_v.save(gradient_v_path)
    image_paths.append(gradient_v_path)
    print(f"Created vertical gradient image at {gradient_v_path}")
    
    # Create pattern images
    # Checkerboard pattern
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
    
    # Concentric circles
    circles = Image.new('RGB', (500, 500), color='white')
    draw = ImageDraw.Draw(circles)
    for r in range(250, 0, -20):
        draw.ellipse([(250-r, 250-r), (250+r, 250+r)], outline='black', width=5)
    circles_path = os.path.join(output_dir, 'circles.jpg')
    circles.save(circles_path)
    image_paths.append(circles_path)
    print(f"Created concentric circles image at {circles_path}")
    
    # Spiral pattern
    spiral = Image.new('RGB', (500, 500), color='white')
    draw = ImageDraw.Draw(spiral)
    center_x, center_y = 250, 250
    max_radius = 240
    for angle in range(0, 360*8, 5):
        rad = angle * 3.14159 / 180
        radius = max_radius * (angle / (360*8))
        x = center_x + radius * np.cos(rad)
        y = center_y + radius * np.sin(rad)
        draw.ellipse([(x-2, y-2), (x+2, y+2)], fill='black')
    spiral_path = os.path.join(output_dir, 'spiral.jpg')
    spiral.save(spiral_path)
    image_paths.append(spiral_path)
    print(f"Created spiral image at {spiral_path}")
    
    # Create composition test images
    # High contrast image
    contrast_img = Image.new('RGB', (500, 500), color='white')
    draw = ImageDraw.Draw(contrast_img)
    for i in range(0, 500, 20):
        draw.rectangle([(i, 0), (i+10, 500)], fill='black')
    contrast_path = os.path.join(output_dir, 'high_contrast.jpg')
    contrast_img.save(contrast_path)
    image_paths.append(contrast_path)
    print(f"Created high contrast image at {contrast_path}")
    
    # Low contrast image
    soft_img = Image.new('RGB', (500, 500), color=(200, 200, 220))
    for i in range(500):
        for j in range(500):
            # Add slight variations in color
            r = random.randint(190, 210)
            g = random.randint(190, 210)
            b = random.randint(210, 230)
            soft_img.putpixel((i, j), (r, g, b))
    soft_path = os.path.join(output_dir, 'low_contrast.jpg')
    soft_img.save(soft_path)
    image_paths.append(soft_path)
    print(f"Created low contrast image at {soft_path}")
    
    # Chaotic image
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
    print(f"Created chaotic image at {chaotic_path}")
    
    # Symmetric image
    symmetric_img = Image.new('RGB', (500, 500), color='white')
    draw = ImageDraw.Draw(symmetric_img)
    for i in range(10):
        size = random.randint(20, 100)
        x = random.randint(0, 250 - size)
        y = random.randint(0, 500 - size)
        r = random.randint(0, 255)
        g = random.randint(0, 255)
        b = random.randint(0, 255)
        # Draw on left side
        draw.rectangle([(x, y), (x+size, y+size)], fill=(r, g, b))
        # Draw mirrored on right side
        draw.rectangle([(500-x-size, y), (500-x, y+size)], fill=(r, g, b))
    symmetric_path = os.path.join(output_dir, 'symmetric.jpg')
    symmetric_img.save(symmetric_path)
    image_paths.append(symmetric_path)
    print(f"Created symmetric image at {symmetric_path}")
    
    # Dark image
    dark_img = Image.new('RGB', (500, 500), color=(30, 30, 40))
    dark_path = os.path.join(output_dir, 'dark.jpg')
    dark_img.save(dark_path)
    image_paths.append(dark_path)
    print(f"Created dark image at {dark_path}")
    
    # Bright image
    bright_img = Image.new('RGB', (500, 500), color=(240, 240, 220))
    bright_path = os.path.join(output_dir, 'bright.jpg')
    bright_img.save(bright_path)
    image_paths.append(bright_path)
    print(f"Created bright image at {bright_path}")
    
    return image_paths

def plot_emotions(image_path, emotions, output_dir, title=None):
    """
    Plot the detected emotions for an image.
    
    Args:
        image_path: Path to the image
        emotions: Dictionary of emotions and their scores
        output_dir: Directory to save the plot
        title: Optional title for the plot
    
    Returns:
        Path to the saved plot
    """
    # Load the image
    img = Image.open(image_path)
    
    # Create the figure
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
    
    # Display the image
    ax1.imshow(img)
    ax1.set_title(title or os.path.basename(image_path))
    ax1.axis('off')
    
    # Sort emotions by score
    sorted_emotions = sorted(emotions.items(), key=lambda x: x[1], reverse=True)
    labels = [e for e, _ in sorted_emotions]
    scores = [s for _, s in sorted_emotions]
    
    # Plot the emotions
    colors = plt.cm.viridis(np.linspace(0, 1, len(sorted_emotions)))
    bars = ax2.barh(labels, scores, color=colors)
    ax2.set_xlim(0, 1)
    ax2.set_title('Detected Emotions')
    ax2.set_xlabel('Score')
    
    # Add the scores as text
    for i, (emotion, score) in enumerate(sorted_emotions):
        ax2.text(score + 0.01, i, f'{score:.2f}', va='center')
    
    # Save the plot
    plot_path = os.path.join(output_dir, f'emotions_{os.path.basename(image_path).split(".")[0]}.png')
    plt.tight_layout()
    plt.savefig(plot_path)
    plt.close()
    
    return plot_path

def test_color_analysis(analyzer, image_paths, output_dir):
    """
    Test the color analysis functionality.
    
    Args:
        analyzer: EmotionAnalyzer instance
        image_paths: List of image paths to test
        output_dir: Directory to save the results
    
    Returns:
        Dictionary with test results
    """
    print("\n=== Testing Color Analysis ===")
    results = {}
    
    for image_path in image_paths:
        print(f"Analyzing colors in {os.path.basename(image_path)}...")
        color_emotions = analyzer.extract_color_features(image_path)
        
        # Plot the results
        plot_path = plot_emotions(
            image_path, 
            color_emotions, 
            output_dir, 
            title=f"Color Analysis: {os.path.basename(image_path)}"
        )
        
        # Store results
        results[os.path.basename(image_path)] = {
            'color_emotions': color_emotions,
            'plot_path': plot_path
        }
        
        # Print top 3 emotions
        top_emotions = sorted(color_emotions.items(), key=lambda x: x[1], reverse=True)[:3]
        print(f"  Top emotions: {', '.join([f'{e}: {s:.2f}' for e, s in top_emotions])}")
    
    return results

def test_composition_analysis(analyzer, image_paths, output_dir):
    """
    Test the composition analysis functionality.
    
    Args:
        analyzer: EmotionAnalyzer instance
        image_paths: List of image paths to test
        output_dir: Directory to save the results
    
    Returns:
        Dictionary with test results
    """
    print("\n=== Testing Composition Analysis ===")
    results = {}
    
    for image_path in image_paths:
        print(f"Analyzing composition of {os.path.basename(image_path)}...")
        composition_emotions = analyzer.analyze_composition(image_path)
        
        # Plot the results
        plot_path = plot_emotions(
            image_path, 
            composition_emotions, 
            output_dir, 
            title=f"Composition Analysis: {os.path.basename(image_path)}"
        )
        
        # Store results
        results[os.path.basename(image_path)] = {
            'composition_emotions': composition_emotions,
            'plot_path': plot_path
        }
        
        # Print top 3 emotions
        top_emotions = sorted(composition_emotions.items(), key=lambda x: x[1], reverse=True)[:3]
        print(f"  Top emotions: {', '.join([f'{e}: {s:.2f}' for e, s in top_emotions])}")
    
    return results

def test_combined_analysis(analyzer, image_paths, output_dir):
    """
    Test the combined emotion analysis functionality.
    
    Args:
        analyzer: EmotionAnalyzer instance
        image_paths: List of image paths to test
        output_dir: Directory to save the results
    
    Returns:
        Dictionary with test results
    """
    print("\n=== Testing Combined Analysis ===")
    results = {}
    
    for image_path in image_paths:
        print(f"Analyzing emotions in {os.path.basename(image_path)}...")
        emotions = analyzer.analyze_image_for_emotions(image_path)
        
        # Plot the results
        plot_path = plot_emotions(
            image_path, 
            emotions, 
            output_dir, 
            title=f"Combined Analysis: {os.path.basename(image_path)}"
        )
        
        # Store results
        results[os.path.basename(image_path)] = {
            'emotions': emotions,
            'plot_path': plot_path
        }
        
        # Print top 3 emotions
        top_emotions = sorted(emotions.items(), key=lambda x: x[1], reverse=True)[:3]
        print(f"  Top emotions: {', '.join([f'{e}: {s:.2f}' for e, s in top_emotions])}")
    
    return results

def test_model_saving_loading(analyzer, output_dir):
    """
    Test saving and loading the emotion analyzer model.
    
    Args:
        analyzer: EmotionAnalyzer instance
        output_dir: Directory to save the model
    
    Returns:
        Boolean indicating success
    """
    print("\n=== Testing Model Saving and Loading ===")
    
    # Save the model
    model_path = os.path.join(output_dir, 'emotion_analyzer_test.pkl')
    print(f"Saving model to {model_path}...")
    analyzer.save_model(model_path)
    
    # Create a new analyzer instance
    print("Creating new analyzer instance...")
    new_analyzer = EmotionAnalyzer()
    
    # Load the saved model
    print(f"Loading model from {model_path}...")
    success = new_analyzer.load_model(model_path)
    
    if success:
        print("Model loaded successfully!")
        
        # Check if the emotion references were loaded
        if hasattr(new_analyzer, 'emotion_reference') and new_analyzer.emotion_reference:
            print(f"Loaded {len(new_analyzer.emotion_reference)} emotion references")
            return True
        else:
            print("Warning: No emotion references were loaded")
            return False
    else:
        print("Failed to load model")
        return False

def benchmark_performance(analyzer, image_paths):
    """
    Benchmark the performance of the emotion analyzer.
    
    Args:
        analyzer: EmotionAnalyzer instance
        image_paths: List of image paths to test
    
    Returns:
        Dictionary with benchmark results
    """
    print("\n=== Benchmarking Performance ===")
    
    results = {
        'color_analysis': [],
        'composition_analysis': [],
        'combined_analysis': [],
        'feature_extraction': []
    }
    
    # Benchmark feature extraction
    print("Benchmarking feature extraction...")
    for image_path in tqdm(image_paths):
        start_time = time.time()
        features = analyzer.extract_image_features(image_path)
        elapsed = time.time() - start_time
        results['feature_extraction'].append(elapsed)
    
    # Benchmark color analysis
    print("Benchmarking color analysis...")
    for image_path in tqdm(image_paths):
        start_time = time.time()
        analyzer.extract_color_features(image_path)
        elapsed = time.time() - start_time
        results['color_analysis'].append(elapsed)
    
    # Benchmark composition analysis
    print("Benchmarking composition analysis...")
    for image_path in tqdm(image_paths):
        start_time = time.time()
        analyzer.analyze_composition(image_path)
        elapsed = time.time() - start_time
        results['composition_analysis'].append(elapsed)
    
    # Benchmark combined analysis
    print("Benchmarking combined analysis...")
    for image_path in tqdm(image_paths):
        start_time = time.time()
        analyzer.analyze_image_for_emotions(image_path)
        elapsed = time.time() - start_time
        results['combined_analysis'].append(elapsed)
    
    # Calculate statistics
    stats = {}
    for key, times in results.items():
        stats[key] = {
            'mean': np.mean(times),
            'median': np.median(times),
            'min': np.min(times),
            'max': np.max(times),
            'total': np.sum(times)
        }
    
    # Print results
    print("\nPerformance Benchmark Results:")
    for key, stat in stats.items():
        print(f"  {key}:")
        print(f"    Mean: {stat['mean']:.4f}s")
        print(f"    Median: {stat['median']:.4f}s")
        print(f"    Min: {stat['min']:.4f}s")
        print(f"    Max: {stat['max']:.4f}s")
        print(f"    Total: {stat['total']:.4f}s")
    
    return stats

def create_html_report(results, output_dir):
    """
    Create an HTML report of the test results.
    
    Args:
        results: Dictionary with test results
        output_dir: Directory to save the report
    
    Returns:
        Path to the HTML report
    """
    print("\n=== Creating HTML Report ===")
    
    html_path = os.path.join(output_dir, 'emotion_analyzer_test_report.html')
    
    # Create HTML content
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Emotion Analyzer Test Report</title>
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
            .image-container {
                display: flex;
                flex-wrap: wrap;
                gap: 20px;
                margin-top: 20px;
            }
            .image-item {
                border: 1px solid #ddd;
                padding: 10px;
                border-radius: 5px;
                max-width: 600px;
            }
            .image-item img {
                max-width: 100%;
                height: auto;
            }
            table {
                border-collapse: collapse;
                width: 100%;
                margin-top: 20px;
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
        <h1>Emotion Analyzer Test Report</h1>
        <p>Generated on: """ + time.strftime("%Y-%m-%d %H:%M:%S") + """</p>
        
        <div class="section">
            <h2>Color Analysis Results</h2>
            <div class="image-container">
    """
    
    # Add color analysis results
    for image_name, data in results['color_analysis'].items():
        plot_path = os.path.basename(data['plot_path'])
        html += f"""
                <div class="image-item">
                    <h3>{image_name}</h3>
                    <img src="{plot_path}" alt="Color analysis for {image_name}">
                    <h4>Top Emotions:</h4>
                    <ul>
        """
        
        # Add top emotions
        top_emotions = sorted(data['color_emotions'].items(), key=lambda x: x[1], reverse=True)[:5]
        for emotion, score in top_emotions:
            html += f"<li>{emotion}: {score:.2f}</li>"
        
        html += """
                    </ul>
                </div>
        """
    
    html += """
            </div>
        </div>
        
        <div class="section">
            <h2>Composition Analysis Results</h2>
            <div class="image-container">
    """
    
    # Add composition analysis results
    for image_name, data in results['composition_analysis'].items():
        plot_path = os.path.basename(data['plot_path'])
        html += f"""
                <div class="image-item">
                    <h3>{image_name}</h3>
                    <img src="{plot_path}" alt="Composition analysis for {image_name}">
                    <h4>Top Emotions:</h4>
                    <ul>
        """
        
        # Add top emotions
        top_emotions = sorted(data['composition_emotions'].items(), key=lambda x: x[1], reverse=True)[:5]
        for emotion, score in top_emotions:
            html += f"<li>{emotion}: {score:.2f}</li>"
        
        html += """
                    </ul>
                </div>
        """
    
    html += """
            </div>
        </div>
        
        <div class="section">
            <h2>Combined Analysis Results</h2>
            <div class="image-container">
    """
    
    # Add combined analysis results
    for image_name, data in results['combined_analysis'].items():
        plot_path = os.path.basename(data['plot_path'])
        html += f"""
                <div class="image-item">
                    <h3>{image_name}</h3>
                    <img src="{plot_path}" alt="Combined analysis for {image_name}">
                    <h4>Top Emotions:</h4>
                    <ul>
        """
        
        # Add top emotions
        top_emotions = sorted(data['emotions'].items(), key=lambda x: x[1], reverse=True)
        for emotion, score in top_emotions:
            html += f"<li>{emotion}: {score:.2f}</li>"
        
        html += """
                    </ul>
                </div>
        """
    
    html += """
            </div>
        </div>
        
        <div class="section">
            <h2>Performance Benchmark</h2>
            <table>
                <tr>
                    <th>Operation</th>
                    <th>Mean Time (s)</th>
                    <th>Median Time (s)</th>
                    <th>Min Time (s)</th>
                    <th>Max Time (s)</th>
                    <th>Total Time (s)</th>
                </tr>
    """
    
    # Add benchmark results
    for operation, stats in results['benchmark'].items():
        html += f"""
                <tr>
                    <td>{operation}</td>
                    <td>{stats['mean']:.4f}</td>
                    <td>{stats['median']:.4f}</td>
                    <td>{stats['min']:.4f}</td>
                    <td>{stats['max']:.4f}</td>
                    <td>{stats['total']:.4f}</td>
                </tr>
        """
    
    html += """
            </table>
        </div>
        
        <div class="section">
            <h2>Model Saving/Loading Test</h2>
            <p>Result: """ + ("Success" if results['model_test'] else "Failed") + """</p>
        </div>
    </body>
    </html>
    """
    
    # Write HTML to file
    with open(html_path, 'w') as f:
        f.write(html)
    
    print(f"HTML report created at {html_path}")
    return html_path

def main():
    parser = argparse.ArgumentParser(description='Test the EmotionAnalyzer on sample images')
    parser.add_argument('--dataset', type=str, help='Path to the dataset for reference')
    parser.add_argument('--model', type=str, help='Path to a saved emotion analyzer model')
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
    analyzer = EmotionAnalyzer(dataset_path=args.dataset)
    
    # Load model if provided
    if args.model and os.path.exists(args.model):
        print(f"Loading model from {args.model}...")
        analyzer.load_model(args.model)
    
    # Run tests
    color_results = test_color_analysis(analyzer, image_paths, output_dir)
    composition_results = test_composition_analysis(analyzer, image_paths, output_dir)
    combined_results = test_combined_analysis(analyzer, image_paths, output_dir)
    model_test_result = test_model_saving_loading(analyzer, output_dir)
    benchmark_results = benchmark_performance(analyzer, image_paths)
    
    # Compile all results
    all_results = {
        'color_analysis': color_results,
        'composition_analysis': composition_results,
        'combined_analysis': combined_results,
        'model_test': model_test_result,
        'benchmark': benchmark_results
    }
    
    # Create HTML report
    html_path = create_html_report(all_results, output_dir)
    
    # Save results as JSON
    results_path = os.path.join(output_dir, 'test_results.json')
    with open(results_path, 'w') as f:
        # Convert results to serializable format
        serializable_results = {
            'color_analysis': {k: {'color_emotions': v['color_emotions'], 'plot_path': v['plot_path']} for k, v in color_results.items()},
            'composition_analysis': {k: {'composition_emotions': v['composition_emotions'], 'plot_path': v['plot_path']} for k, v in composition_results.items()},
            'combined_analysis': {k: {'emotions': v['emotions'], 'plot_path': v['plot_path']} for k, v in combined_results.items()},
            'model_test': model_test_result,
            'benchmark': benchmark_results
        }
        json.dump(serializable_results, f, indent=2)
    
    print(f"\nTest complete! Results saved to {output_dir}")
    print(f"HTML report: {html_path}")
    print(f"JSON results: {results_path}")
    print(f"Analyzed {len(image_paths)} test images")

if __name__ == '__main__':
    main()