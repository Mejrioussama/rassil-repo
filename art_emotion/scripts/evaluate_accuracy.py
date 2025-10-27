#!/usr/bin/env python
"""
Script to evaluate the accuracy of the EmotionAnalyzer using the WikiArt Emotions dataset.

This script:
1. Loads the WikiArt Emotions dataset
2. Analyzes a subset of images with the EmotionAnalyzer
3. Compares the predicted emotions with the ground truth labels
4. Calculates accuracy metrics and generates a report

Usage:
    python evaluate_accuracy.py --dataset PATH_TO_DATASET [--model PATH_TO_MODEL] [--output-dir PATH_TO_OUTPUT]
"""

import os
import sys
import argparse
import time
import json
import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
from tqdm import tqdm
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import seaborn as sns

# Add the project root to the Python path
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(script_dir, '..', '..'))
sys.path.insert(0, project_root)

# Import the EmotionAnalyzer
from art_emotion.emotion_analyzer import EmotionAnalyzer, EMOTION_LABELS

# Mapping from WikiArt emotions to our emotion labels
EMOTION_MAPPING = {
    "amusement": "joy",
    "anger": "anger",
    "awe": "surprise",
    "contentment": "calmness",
    "disgust": "disgust",
    "excitement": "joy",
    "fear": "fear",
    "sadness": "sadness",
    "something else": "neutral"
}

def load_wikiart_dataset(dataset_path):
    """
    Load the WikiArt Emotions dataset.
    
    Args:
        dataset_path: Path to the dataset directory or CSV file
    
    Returns:
        DataFrame with image paths and emotion labels
    """
    dataset_path = Path(dataset_path)
    
    if dataset_path.is_file() and dataset_path.suffix == '.csv':
        # Load directly from CSV
        print(f"Loading dataset from CSV: {dataset_path}")
        df = pd.read_csv(dataset_path)
        return df
    
    # Try to find the annotations file in the dataset directory
    if dataset_path.is_dir():
        annotations_path = dataset_path / "WikiArt-Emotions.csv"
        if annotations_path.exists():
            print(f"Loading annotations from {annotations_path}")
            df = pd.read_csv(annotations_path)
            
            # Add image paths
            images_dir = dataset_path / "images"
            if images_dir.exists():
                df['image_path'] = df['Image_id'].apply(lambda x: str(images_dir / f"{x}.jpg"))
                
                # Filter to only include images that exist
                df = df[df['image_path'].apply(lambda x: os.path.exists(x))]
                
                return df
    
    raise ValueError(f"Could not load WikiArt Emotions dataset from {dataset_path}")

def map_emotions(df):
    """
    Map WikiArt emotions to our emotion labels.
    
    Args:
        df: DataFrame with WikiArt emotion columns
    
    Returns:
        DataFrame with mapped emotion columns
    """
    # Create a copy to avoid modifying the original
    mapped_df = df.copy()
    
    # Add mapped emotion columns
    for our_emotion in EMOTION_LABELS:
        mapped_df[our_emotion] = 0.0
    
    # Map WikiArt emotions to our emotions
    for wikiart_emotion, our_emotion in EMOTION_MAPPING.items():
        if wikiart_emotion in df.columns:
            mapped_df[our_emotion] += df[wikiart_emotion]
    
    # Normalize the mapped emotions
    for i, row in mapped_df.iterrows():
        emotion_scores = {e: row[e] for e in EMOTION_LABELS}
        total = sum(emotion_scores.values())
        if total > 0:
            for emotion in EMOTION_LABELS:
                mapped_df.at[i, emotion] = emotion_scores[emotion] / total
    
    return mapped_df

def get_dominant_emotion(row, emotion_labels):
    """
    Get the dominant emotion from a row of emotion scores.
    
    Args:
        row: DataFrame row with emotion columns
        emotion_labels: List of emotion column names
    
    Returns:
        Name of the dominant emotion
    """
    emotion_scores = {e: row[e] for e in emotion_labels}
    return max(emotion_scores.items(), key=lambda x: x[1])[0]

def evaluate_analyzer(analyzer, dataset_df, num_samples=100, threshold=0.5):
    """
    Evaluate the EmotionAnalyzer on the dataset.
    
    Args:
        analyzer: EmotionAnalyzer instance
        dataset_df: DataFrame with image paths and emotion labels
        num_samples: Number of images to evaluate
        threshold: Threshold for considering an emotion as present
    
    Returns:
        Dictionary with evaluation results
    """
    # Sample images to evaluate
    if len(dataset_df) > num_samples:
        eval_df = dataset_df.sample(num_samples, random_state=42)
    else:
        eval_df = dataset_df
    
    results = {
        'predictions': [],
        'ground_truth': [],
        'accuracy': {},
        'precision': {},
        'recall': {},
        'f1': {},
        'confusion_matrix': None
    }
    
    # Get the dominant emotion for each image in the ground truth
    eval_df['dominant_emotion'] = eval_df.apply(
        lambda row: get_dominant_emotion(row, EMOTION_LABELS), axis=1
    )
    
    # Analyze each image
    for i, row in tqdm(eval_df.iterrows(), total=len(eval_df), desc="Evaluating images"):
        image_path = row['image_path']
        
        if not os.path.exists(image_path):
            print(f"Skipping {image_path}: File not found")
            continue
        
        try:
            # Get predicted emotions
            predicted_emotions = analyzer.analyze_image_for_emotions(image_path)
            
            # Get the dominant predicted emotion
            dominant_predicted = max(predicted_emotions.items(), key=lambda x: x[1])[0]
            
            # Get the ground truth emotions
            ground_truth = {e: row[e] for e in EMOTION_LABELS}
            
            # Get the dominant ground truth emotion
            dominant_ground_truth = row['dominant_emotion']
            
            # Store the results
            results['predictions'].append({
                'image_path': image_path,
                'emotions': predicted_emotions,
                'dominant_emotion': dominant_predicted
            })
            
            results['ground_truth'].append({
                'image_path': image_path,
                'emotions': ground_truth,
                'dominant_emotion': dominant_ground_truth
            })
            
        except Exception as e:
            print(f"Error analyzing {image_path}: {e}")
    
    # Calculate accuracy metrics
    if results['predictions']:
        # Get lists of dominant emotions
        y_true = [gt['dominant_emotion'] for gt in results['ground_truth']]
        y_pred = [pred['dominant_emotion'] for pred in results['predictions']]
        
        # Calculate overall accuracy
        results['accuracy']['overall'] = accuracy_score(y_true, y_pred)
        
        # Calculate per-emotion metrics
        for emotion in EMOTION_LABELS:
            # Convert to binary classification for this emotion
            y_true_binary = [1 if e == emotion else 0 for e in y_true]
            y_pred_binary = [1 if e == emotion else 0 for e in y_pred]
            
            # Calculate metrics
            results['precision'][emotion] = precision_score(y_true_binary, y_pred_binary, zero_division=0)
            results['recall'][emotion] = recall_score(y_true_binary, y_pred_binary, zero_division=0)
            results['f1'][emotion] = f1_score(y_true_binary, y_pred_binary, zero_division=0)
        
        # Calculate confusion matrix
        results['confusion_matrix'] = confusion_matrix(
            y_true, y_pred, labels=EMOTION_LABELS
        ).tolist()
    
    return results

def plot_confusion_matrix(confusion_matrix, labels, output_path):
    """
    Plot a confusion matrix.
    
    Args:
        confusion_matrix: Confusion matrix as a 2D array
        labels: List of class labels
        output_path: Path to save the plot
    
    Returns:
        Path to the saved plot
    """
    plt.figure(figsize=(10, 8))
    sns.heatmap(
        confusion_matrix, 
        annot=True, 
        fmt='d', 
        cmap='Blues',
        xticklabels=labels,
        yticklabels=labels
    )
    plt.xlabel('Predicted')
    plt.ylabel('True')
    plt.title('Confusion Matrix')
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()
    
    return output_path

def plot_metrics(metrics, output_dir):
    """
    Plot evaluation metrics.
    
    Args:
        metrics: Dictionary with evaluation metrics
        output_dir: Directory to save the plots
    
    Returns:
        Dictionary with paths to the saved plots
    """
    plot_paths = {}
    
    # Plot precision, recall, and F1 for each emotion
    plt.figure(figsize=(12, 8))
    emotions = list(metrics['precision'].keys())
    precision = [metrics['precision'][e] for e in emotions]
    recall = [metrics['recall'][e] for e in emotions]
    f1 = [metrics['f1'][e] for e in emotions]
    
    x = np.arange(len(emotions))
    width = 0.25
    
    plt.bar(x - width, precision, width, label='Precision')
    plt.bar(x, recall, width, label='Recall')
    plt.bar(x + width, f1, width, label='F1')
    
    plt.xlabel('Emotion')
    plt.ylabel('Score')
    plt.title('Precision, Recall, and F1 by Emotion')
    plt.xticks(x, emotions, rotation=45)
    plt.legend()
    plt.tight_layout()
    
    metrics_path = os.path.join(output_dir, 'emotion_metrics.png')
    plt.savefig(metrics_path)
    plt.close()
    
    plot_paths['metrics'] = metrics_path
    
    # Plot confusion matrix
    if metrics['confusion_matrix']:
        cm_path = os.path.join(output_dir, 'confusion_matrix.png')
        plot_confusion_matrix(
            np.array(metrics['confusion_matrix']),
            EMOTION_LABELS,
            cm_path
        )
        plot_paths['confusion_matrix'] = cm_path
    
    return plot_paths

def generate_report(results, plot_paths, output_dir):
    """
    Generate an HTML report of the evaluation results.
    
    Args:
        results: Dictionary with evaluation results
        plot_paths: Dictionary with paths to the plots
        output_dir: Directory to save the report
    
    Returns:
        Path to the HTML report
    """
    report_path = os.path.join(output_dir, 'evaluation_report.html')
    
    # Create HTML content
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>EmotionAnalyzer Evaluation Report</title>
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
            .plot-container {
                text-align: center;
                margin: 20px 0;
            }
            .plot-container img {
                max-width: 100%;
                height: auto;
            }
        </style>
    </head>
    <body>
        <h1>EmotionAnalyzer Evaluation Report</h1>
        <p>Generated on: """ + time.strftime("%Y-%m-%d %H:%M:%S") + """</p>
        
        <div class="section">
            <h2>Summary</h2>
            <p>Total images evaluated: """ + str(len(results['predictions'])) + """</p>
            <p>Overall accuracy: """ + f"{results['accuracy']['overall']:.2f}" + """</p>
        </div>
        
        <div class="section">
            <h2>Metrics by Emotion</h2>
            <table>
                <tr>
                    <th>Emotion</th>
                    <th>Precision</th>
                    <th>Recall</th>
                    <th>F1 Score</th>
                </tr>
    """
    
    # Add metrics for each emotion
    for emotion in EMOTION_LABELS:
        html += f"""
                <tr>
                    <td>{emotion}</td>
                    <td>{results['precision'][emotion]:.2f}</td>
                    <td>{results['recall'][emotion]:.2f}</td>
                    <td>{results['f1'][emotion]:.2f}</td>
                </tr>
        """
    
    html += """
            </table>
            
            <div class="plot-container">
                <h3>Metrics Visualization</h3>
                <img src="emotion_metrics.png" alt="Emotion Metrics">
            </div>
            
            <div class="plot-container">
                <h3>Confusion Matrix</h3>
                <img src="confusion_matrix.png" alt="Confusion Matrix">
            </div>
        </div>
        
        <div class="section">
            <h2>Sample Predictions</h2>
            <table>
                <tr>
                    <th>Image</th>
                    <th>Predicted Dominant Emotion</th>
                    <th>True Dominant Emotion</th>
                    <th>Correct?</th>
                </tr>
    """
    
    # Add sample predictions (first 20)
    for i in range(min(20, len(results['predictions']))):
        pred = results['predictions'][i]
        gt = results['ground_truth'][i]
        correct = pred['dominant_emotion'] == gt['dominant_emotion']
        
        html += f"""
                <tr>
                    <td>{os.path.basename(pred['image_path'])}</td>
                    <td>{pred['dominant_emotion']}</td>
                    <td>{gt['dominant_emotion']}</td>
                    <td>{"✓" if correct else "✗"}</td>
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
    
    return report_path

def main():
    parser = argparse.ArgumentParser(description='Evaluate the EmotionAnalyzer using the WikiArt Emotions dataset')
    parser.add_argument('--dataset', type=str, required=True, help='Path to the WikiArt Emotions dataset')
    parser.add_argument('--model', type=str, help='Path to a saved emotion analyzer model')
    parser.add_argument('--output-dir', type=str, default='evaluation_output', help='Directory to save evaluation results')
    parser.add_argument('--num-samples', type=int, default=100, help='Number of images to evaluate')
    
    args = parser.parse_args()
    
    # Create output directory
    output_dir = args.output_dir
    os.makedirs(output_dir, exist_ok=True)
    
    # Load the dataset
    try:
        dataset_df = load_wikiart_dataset(args.dataset)
        print(f"Loaded dataset with {len(dataset_df)} images")
        
        # Map WikiArt emotions to our emotion labels
        mapped_df = map_emotions(dataset_df)
        print(f"Mapped emotions to {len(EMOTION_LABELS)} categories")
        
    except Exception as e:
        print(f"Error loading dataset: {e}")
        return
    
    # Initialize the EmotionAnalyzer
    print("Initializing EmotionAnalyzer...")
    analyzer = EmotionAnalyzer()
    
    # Load model if provided
    if args.model and os.path.exists(args.model):
        print(f"Loading model from {args.model}...")
        analyzer.load_model(args.model)
    
    # Evaluate the analyzer
    print(f"Evaluating on {args.num_samples} images...")
    results = evaluate_analyzer(analyzer, mapped_df, num_samples=args.num_samples)
    
    # Plot metrics
    print("Generating plots...")
    plot_paths = plot_metrics(results, output_dir)
    
    # Generate report
    print("Generating report...")
    report_path = generate_report(results, plot_paths, output_dir)
    
    # Save results as JSON
    results_path = os.path.join(output_dir, 'evaluation_results.json')
    with open(results_path, 'w') as f:
        # Convert numpy values to Python types for JSON serialization
        serializable_results = {
            'accuracy': {k: float(v) for k, v in results['accuracy'].items()},
            'precision': {k: float(v) for k, v in results['precision'].items()},
            'recall': {k: float(v) for k, v in results['recall'].items()},
            'f1': {k: float(v) for k, v in results['f1'].items()},
            'confusion_matrix': results['confusion_matrix'],
            'num_samples': len(results['predictions'])
        }
        json.dump(serializable_results, f, indent=2)
    
    print(f"\nEvaluation complete!")
    print(f"Evaluated on {len(results['predictions'])} images")
    print(f"Overall accuracy: {results['accuracy']['overall']:.2f}")
    print(f"Report saved to: {report_path}")
    print(f"Results saved to: {results_path}")

if __name__ == '__main__':
    main()