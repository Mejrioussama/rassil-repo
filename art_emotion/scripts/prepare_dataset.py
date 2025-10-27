#!/usr/bin/env python
"""
Script to download and prepare the WikiArt Emotions dataset for use with the EmotionAnalyzer.

This script:
1. Downloads the WikiArt Emotions dataset from Kaggle (if not already downloaded)
2. Organizes the images into directories by dominant emotion
3. Creates a CSV file with image paths and emotion scores
4. Prepares the dataset for use with the EmotionAnalyzer

Usage:
    python prepare_dataset.py --download --kaggle-username YOUR_USERNAME --kaggle-key YOUR_KEY
    python prepare_dataset.py --organize --dataset-path /path/to/wikiart
    python prepare_dataset.py --create-csv --dataset-path /path/to/wikiart

Requirements:
    - kaggle API credentials (for downloading)
    - pandas
    - tqdm
"""

import os
import argparse
import pandas as pd
import shutil
from pathlib import Path
import subprocess
import zipfile
from tqdm import tqdm
import json

# Emotion categories from the WikiArt Emotions dataset
EMOTIONS = [
    "amusement", "anger", "awe", "contentment", "disgust", 
    "excitement", "fear", "sadness", "something else"
]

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

def download_dataset(args):
    """
    Download the WikiArt Emotions dataset from Kaggle.
    
    Args:
        args: Command line arguments
    """
    if not args.kaggle_username or not args.kaggle_key:
        print("Error: Kaggle username and API key are required for downloading.")
        print("Get your API key from https://www.kaggle.com/settings")
        return False
    
    # Set Kaggle API credentials
    os.environ['KAGGLE_USERNAME'] = args.kaggle_username
    os.environ['KAGGLE_KEY'] = args.kaggle_key
    
    # Create dataset directory if it doesn't exist
    dataset_dir = args.dataset_path or "wikiart_dataset"
    os.makedirs(dataset_dir, exist_ok=True)
    
    print(f"Downloading WikiArt Emotions dataset to {dataset_dir}...")
    
    try:
        # Download the dataset using the Kaggle API
        subprocess.run([
            "kaggle", "datasets", "download", 
            "akmittal/wikiart-emotions", 
            "-p", dataset_dir
        ], check=True)
        
        # Extract the downloaded zip file
        zip_path = os.path.join(dataset_dir, "wikiart-emotions.zip")
        if os.path.exists(zip_path):
            print(f"Extracting {zip_path}...")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(dataset_dir)
            
            # Remove the zip file after extraction
            os.remove(zip_path)
            print("Dataset downloaded and extracted successfully.")
            return True
        else:
            print(f"Error: Downloaded zip file not found at {zip_path}")
            return False
            
    except Exception as e:
        print(f"Error downloading dataset: {e}")
        return False

def organize_dataset(args):
    """
    Organize the WikiArt Emotions dataset by dominant emotion.
    
    Args:
        args: Command line arguments
    """
    dataset_dir = args.dataset_path
    if not dataset_dir or not os.path.exists(dataset_dir):
        print(f"Error: Dataset directory {dataset_dir} not found.")
        return False
    
    # Load the annotations
    annotations_path = os.path.join(dataset_dir, "WikiArt-Emotions.csv")
    if not os.path.exists(annotations_path):
        print(f"Error: Annotations file not found at {annotations_path}")
        return False
    
    print(f"Loading annotations from {annotations_path}...")
    df = pd.read_csv(annotations_path)
    
    # Create directories for each emotion
    organized_dir = os.path.join(dataset_dir, "organized_by_emotion")
    os.makedirs(organized_dir, exist_ok=True)
    
    for emotion in EMOTIONS:
        mapped_emotion = EMOTION_MAPPING.get(emotion, emotion)
        os.makedirs(os.path.join(organized_dir, mapped_emotion), exist_ok=True)
    
    # Images directory
    images_dir = os.path.join(dataset_dir, "images")
    if not os.path.exists(images_dir):
        print(f"Error: Images directory not found at {images_dir}")
        return False
    
    print("Organizing images by dominant emotion...")
    organized_count = 0
    
    for _, row in tqdm(df.iterrows(), total=len(df)):
        # Get the image filename
        image_id = row['Image_id']
        image_filename = f"{image_id}.jpg"
        image_path = os.path.join(images_dir, image_filename)
        
        if not os.path.exists(image_path):
            continue
        
        # Find the dominant emotion
        emotion_scores = {}
        for emotion in EMOTIONS:
            if emotion in row:
                emotion_scores[emotion] = row[emotion]
        
        if not emotion_scores:
            continue
        
        # Get the dominant emotion
        dominant_emotion = max(emotion_scores.items(), key=lambda x: x[1])[0]
        mapped_emotion = EMOTION_MAPPING.get(dominant_emotion, dominant_emotion)
        
        # Copy the image to the emotion directory
        dest_path = os.path.join(organized_dir, mapped_emotion, image_filename)
        shutil.copy2(image_path, dest_path)
        organized_count += 1
    
    print(f"Successfully organized {organized_count} images by dominant emotion.")
    return True

def create_csv(args):
    """
    Create a CSV file with image paths and emotion scores.
    
    Args:
        args: Command line arguments
    """
    dataset_dir = args.dataset_path
    if not dataset_dir or not os.path.exists(dataset_dir):
        print(f"Error: Dataset directory {dataset_dir} not found.")
        return False
    
    # Load the annotations
    annotations_path = os.path.join(dataset_dir, "WikiArt-Emotions.csv")
    if not os.path.exists(annotations_path):
        print(f"Error: Annotations file not found at {annotations_path}")
        return False
    
    print(f"Loading annotations from {annotations_path}...")
    df = pd.read_csv(annotations_path)
    
    # Images directory
    images_dir = os.path.join(dataset_dir, "images")
    if not os.path.exists(images_dir):
        print(f"Error: Images directory not found at {images_dir}")
        return False
    
    # Create a new DataFrame with image paths and mapped emotion scores
    print("Creating CSV with image paths and emotion scores...")
    
    data = []
    for _, row in tqdm(df.iterrows(), total=len(df)):
        # Get the image filename
        image_id = row['Image_id']
        image_filename = f"{image_id}.jpg"
        image_path = os.path.join(images_dir, image_filename)
        
        if not os.path.exists(image_path):
            continue
        
        # Create a new row with image path and mapped emotions
        new_row = {'image_path': image_path}
        
        # Map the emotions
        for emotion in EMOTIONS:
            if emotion in row:
                mapped_emotion = EMOTION_MAPPING.get(emotion, emotion)
                new_row[mapped_emotion] = row[emotion]
        
        data.append(new_row)
    
    # Create the DataFrame and save to CSV
    new_df = pd.DataFrame(data)
    output_path = os.path.join(dataset_dir, "wikiart_emotions_mapped.csv")
    new_df.to_csv(output_path, index=False)
    
    print(f"Successfully created CSV with {len(new_df)} entries at {output_path}")
    return True

def create_json_config(args):
    """
    Create a JSON configuration file for the dataset.
    
    Args:
        args: Command line arguments
    """
    dataset_dir = args.dataset_path
    if not dataset_dir or not os.path.exists(dataset_dir):
        print(f"Error: Dataset directory {dataset_dir} not found.")
        return False
    
    # Create the configuration
    config = {
        "name": "WikiArt Emotions",
        "description": "Dataset of artwork images with emotion annotations",
        "version": "1.0",
        "source": "https://www.kaggle.com/datasets/akmittal/wikiart-emotions",
        "emotions": list(EMOTION_MAPPING.values()),
        "emotion_mapping": EMOTION_MAPPING,
        "csv_path": os.path.join(dataset_dir, "wikiart_emotions_mapped.csv"),
        "organized_dir": os.path.join(dataset_dir, "organized_by_emotion"),
        "images_dir": os.path.join(dataset_dir, "images"),
        "total_images": 0  # Will be updated
    }
    
    # Count the total number of images
    images_dir = os.path.join(dataset_dir, "images")
    if os.path.exists(images_dir):
        config["total_images"] = len([f for f in os.listdir(images_dir) if f.endswith('.jpg')])
    
    # Save the configuration
    output_path = os.path.join(dataset_dir, "dataset_config.json")
    with open(output_path, 'w') as f:
        json.dump(config, f, indent=4)
    
    print(f"Successfully created dataset configuration at {output_path}")
    return True

def main():
    parser = argparse.ArgumentParser(description='Prepare WikiArt Emotions dataset for emotion analysis')
    
    parser.add_argument('--download', action='store_true', help='Download the dataset from Kaggle')
    parser.add_argument('--organize', action='store_true', help='Organize images by dominant emotion')
    parser.add_argument('--create-csv', action='store_true', help='Create CSV with image paths and emotion scores')
    parser.add_argument('--create-config', action='store_true', help='Create dataset configuration file')
    parser.add_argument('--all', action='store_true', help='Perform all preparation steps')
    
    parser.add_argument('--dataset-path', type=str, help='Path to the dataset directory')
    parser.add_argument('--kaggle-username', type=str, help='Kaggle username for downloading')
    parser.add_argument('--kaggle-key', type=str, help='Kaggle API key for downloading')
    
    args = parser.parse_args()
    
    # If no action is specified, show help
    if not any([args.download, args.organize, args.create_csv, args.create_config, args.all]):
        parser.print_help()
        return
    
    # Perform the requested actions
    if args.download or args.all:
        download_dataset(args)
    
    if args.organize or args.all:
        organize_dataset(args)
    
    if args.create_csv or args.all:
        create_csv(args)
    
    if args.create_config or args.all:
        create_json_config(args)

if __name__ == '__main__':
    main()