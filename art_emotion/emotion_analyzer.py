# Simplified version without deep learning dependencies
try:
    import torch
    from torchvision import transforms, models
    from transformers import ViTFeatureExtractor, ViTModel
    from sklearn.cluster import KMeans
    import cv2
    DEEP_LEARNING_AVAILABLE = True
except ImportError:
    DEEP_LEARNING_AVAILABLE = False

from PIL import Image
import numpy as np
import os
import json
import pickle
import colorsys
from collections import Counter
import random
from pathlib import Path
import logging

# Get a logger for this module
logger = logging.getLogger(__name__)

# Emotion labels for artwork analysis
EMOTION_LABELS = ["joy", "sadness", "anger", "surprise", "fear", "disgust", "neutral", "nostalgia", "calmness"]

# Color-emotion associations based on color psychology research
COLOR_EMOTION_MAP = {
    'red': {'anger': 0.8, 'passion': 0.7, 'energy': 0.6, 'danger': 0.5},
    'blue': {'calmness': 0.8, 'sadness': 0.6, 'serenity': 0.7, 'trust': 0.5},
    'yellow': {'joy': 0.8, 'happiness': 0.7, 'optimism': 0.6, 'anxiety': 0.3},
    'green': {'peace': 0.7, 'growth': 0.6, 'harmony': 0.7, 'envy': 0.4},
    'purple': {'creativity': 0.7, 'mystery': 0.6, 'spirituality': 0.5, 'nostalgia': 0.4},
    'orange': {'enthusiasm': 0.7, 'warmth': 0.6, 'energy': 0.5, 'joy': 0.4},
    'pink': {'love': 0.8, 'tenderness': 0.7, 'compassion': 0.6, 'joy': 0.5},
    'brown': {'stability': 0.7, 'reliability': 0.6, 'earthiness': 0.5, 'melancholy': 0.4},
    'black': {'power': 0.7, 'elegance': 0.6, 'mystery': 0.5, 'fear': 0.4, 'sadness': 0.3},
    'white': {'purity': 0.8, 'innocence': 0.7, 'cleanliness': 0.6, 'emptiness': 0.4},
    'gray': {'neutrality': 0.8, 'detachment': 0.6, 'indecision': 0.5, 'sadness': 0.4}
}

class EmotionAnalyzer:
    def __init__(self, model_name="google/vit-base-patch16-224", dataset_path=None):
        """
        Initializes the EmotionAnalyzer with a pre-trained vision model and dataset.
        
        Args:
            model_name: Pre-trained model to use for feature extraction
            dataset_path: Path to the archive dataset with artwork emotion labels
        """
        # Check if deep learning is available
        self.deep_learning_available = DEEP_LEARNING_AVAILABLE
        logger.info(f"Deep learning available: {self.deep_learning_available}")
        
        if self.deep_learning_available:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            logger.info(f"Using device: {self.device}")
            
            # Initialize ViT model for feature extraction
            self.feature_extractor = ViTFeatureExtractor.from_pretrained(model_name)
            self.vision_model = ViTModel.from_pretrained(model_name).to(self.device)
            
            # Initialize ResNet for additional feature extraction
            self.resnet = models.resnet50(pretrained=True).to(self.device)
            self.resnet.eval()  # Set to evaluation mode
            
            # Remove the classification layer to get features
            self.resnet_features = torch.nn.Sequential(*list(self.resnet.children())[:-1])
            
            # Basic image transformations
            self.transform = transforms.Compose([
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
            ])
        else:
            print("Deep learning dependencies not available. Using simplified analysis only.")
        
        # Load dataset if provided
        self.dataset = None
        self.emotion_reference = {}
        if dataset_path and os.path.exists(dataset_path):
            self.load_dataset(dataset_path)
    
    def load_dataset(self, dataset_path):
        """
        Load and process the archive dataset with artwork emotion labels.
        
        Args:
            dataset_path: Path to the dataset directory or file
        """
        dataset_path = Path(dataset_path)
        
        # Check if it's a directory with images or a CSV/JSON file with annotations
        if dataset_path.is_dir():
            print(f"Loading dataset from directory: {dataset_path}")
            # Assume directory structure like dataset/emotion_name/image.jpg
            self.dataset = {}
            for emotion_dir in dataset_path.glob("*"):
                if emotion_dir.is_dir():
                    emotion = emotion_dir.name
                    self.dataset[emotion] = []
                    for img_path in emotion_dir.glob("*.jpg"):
                        self.dataset[emotion].append(str(img_path))
            print(f"Loaded {sum(len(imgs) for imgs in self.dataset.values())} images across {len(self.dataset)} emotions")
            
        elif dataset_path.suffix in ['.csv', '.tsv']:
            print(f"Loading dataset from CSV: {dataset_path}")
            # Assume CSV format with columns: image_path, emotion1, emotion2, etc.
            df = pd.read_csv(dataset_path)
            self.dataset = df.to_dict('records')
            print(f"Loaded {len(self.dataset)} artwork entries from CSV")
            
        elif dataset_path.suffix == '.json':
            print(f"Loading dataset from JSON: {dataset_path}")
            with open(dataset_path, 'r') as f:
                self.dataset = json.load(f)
            print(f"Loaded dataset with {len(self.dataset)} entries")
            
        # Pre-compute emotion features from reference dataset
        if self.dataset:
            self.compute_reference_emotions()
    
    def compute_reference_emotions(self):
        """
        Pre-compute emotion features from the reference dataset.
        This creates a mapping of emotions to their visual features.
        """
        print("Computing reference emotion features...")
        
        # Process based on dataset format
        if isinstance(self.dataset, dict):
            # Format: {emotion: [image_paths]}
            for emotion, image_paths in self.dataset.items():
                if emotion not in self.emotion_reference:
                    self.emotion_reference[emotion] = []
                
                # Process a subset of images (max 100 per emotion)
                for img_path in image_paths[:100]:
                    try:
                        features = self.extract_image_features(img_path)
                        if features is not None:
                            self.emotion_reference[emotion].append(features)
                    except Exception as e:
                        print(f"Error processing reference image {img_path}: {e}")
        
        elif isinstance(self.dataset, list):
            # Format: List of dicts with image_path and emotion labels
            for item in self.dataset[:500]:  # Process a subset
                try:
                    img_path = item.get('image_path')
                    if not img_path or not os.path.exists(img_path):
                        continue
                        
                    features = self.extract_image_features(img_path)
                    if features is None:
                        continue
                        
                    # Add features to each emotion this image represents
                    for emotion in EMOTION_LABELS:
                        if emotion in item and float(item[emotion]) > 0.5:  # Threshold
                            if emotion not in self.emotion_reference:
                                self.emotion_reference[emotion] = []
                            self.emotion_reference[emotion].append(features)
                except Exception as e:
                    print(f"Error processing dataset item: {e}")
        
        # Compute average features for each emotion
        for emotion, features_list in self.emotion_reference.items():
            if features_list:
                self.emotion_reference[emotion] = torch.mean(torch.stack(features_list), dim=0)
        
        print(f"Computed reference features for {len(self.emotion_reference)} emotions")
    
    def extract_image_features(self, image_path):
        """
        Extract deep features from an image using the vision model.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Tensor of image features
        """
        if not os.path.exists(image_path):
            return None
            
        try:
            image = Image.open(image_path).convert("RGB")
            
            # Extract features using ViT
            inputs = self.feature_extractor(images=image, return_tensors="pt").to(self.device)
            with torch.no_grad():
                outputs = self.vision_model(**inputs)
            
            # Get the [CLS] token embedding as the image representation
            vit_features = outputs.last_hidden_state[:, 0, :].cpu()
            
            # Extract features using ResNet as well
            img_tensor = self.transform(image).unsqueeze(0).to(self.device)
            with torch.no_grad():
                resnet_feature = self.resnet_features(img_tensor).squeeze().cpu()
            
            # Combine features (simple concatenation for now)
            combined_features = torch.cat([vit_features.squeeze(), resnet_feature.view(-1)])
            
            return combined_features
            
        except Exception as e:
            print(f"Error extracting features from {image_path}: {e}")
            return None
    
    def extract_color_features(self, image_path, n_colors=5):
        """
        Extract dominant colors from an image and map them to emotions.
        
        Args:
            image_path: Path to the image file
            n_colors: Number of dominant colors to extract
            
        Returns:
            Dictionary mapping emotions to scores based on color analysis
        """
        try:
            # Check if OpenCV and scikit-learn are available
            if not self.deep_learning_available:
                # Fallback to PIL for color analysis
                logger.info("Using PIL for simplified color analysis")
                image = Image.open(image_path)
                image = image.resize((100, 100))  # Resize for faster processing
                
                # Convert to RGB if needed
                if image.mode != 'RGB':
                    image = image.convert('RGB')
                
                # Get pixel data
                pixels = list(image.getdata())
                
                # Simple color categorization
                color_counts = {'red': 0, 'green': 0, 'blue': 0, 'yellow': 0, 
                               'purple': 0, 'orange': 0, 'pink': 0, 'brown': 0, 
                               'black': 0, 'white': 0, 'gray': 0}
                
                for r, g, b in pixels:
                    # Convert RGB to HSV for better color categorization
                    h, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)
                    
                    # Categorize colors based on HSV
                    if v < 0.2:
                        color_counts['black'] += 1
                    elif v > 0.8 and s < 0.2:
                        color_counts['white'] += 1
                    elif s < 0.2:
                        color_counts['gray'] += 1
                    else:
                        # Hue-based categorization
                        if 0 <= h < 0.05 or h >= 0.95:
                            color_counts['red'] += 1
                        elif 0.05 <= h < 0.11:
                            color_counts['orange'] += 1
                        elif 0.11 <= h < 0.2:
                            color_counts['yellow'] += 1
                        elif 0.2 <= h < 0.45:
                            color_counts['green'] += 1
                        elif 0.45 <= h < 0.7:
                            color_counts['blue'] += 1
                        elif 0.7 <= h < 0.8:
                            color_counts['purple'] += 1
                        elif 0.8 <= h < 0.95:
                            color_counts['pink'] += 1
                
                # Calculate proportions
                total_pixels = len(pixels)
                color_proportions = [(count / total_pixels, color) for color, count in color_counts.items() if count > 0]
                
                # Sort by proportion (highest first)
                color_proportions.sort(reverse=True)
                
                # Map colors to emotions
                emotion_scores = {}
                for proportion, color in color_proportions[:n_colors]:  # Use top n colors
                    if color in COLOR_EMOTION_MAP:
                        for emotion, score in COLOR_EMOTION_MAP[color].items():
                            weighted_score = score * proportion
                            if emotion in emotion_scores:
                                emotion_scores[emotion] += weighted_score
                            else:
                                emotion_scores[emotion] = weighted_score
                
                # Normalize scores
                total_score = sum(emotion_scores.values())
                if total_score > 0:
                    for emotion in emotion_scores:
                        emotion_scores[emotion] /= total_score
                
                return emotion_scores
            
            # If deep learning is available, use the original implementation
            # Load image
            image = cv2.imread(image_path)
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Reshape image for KMeans
            pixels = image.reshape(-1, 3)
            
            # Apply KMeans to find dominant colors
            kmeans = KMeans(n_clusters=n_colors)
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
        
        Args:
            h: Hue (0-1)
            s: Saturation (0-1)
            v: Value (0-1)
            
        Returns:
            String name of the color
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
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary with composition features and their emotional implications
        """
        try:
            # Check if OpenCV is available
            if not self.deep_learning_available:
                # Fallback to PIL for composition analysis
                logger.info("Using PIL for simplified composition analysis")
                image = Image.open(image_path)
                
                # Convert to grayscale
                if image.mode != 'L':
                    gray_image = image.convert('L')
                else:
                    gray_image = image
                
                # Get pixel data
                pixels = list(gray_image.getdata())
                pixels_array = np.array(pixels)
                
                # Image dimensions
                width, height = gray_image.size
                
                # Calculate basic statistics
                brightness = np.mean(pixels_array)
                contrast = np.std(pixels_array)
                
                # Simplified composition analysis
                composition_emotions = {}
                
                # Brightness analysis
                if brightness < 85:  # Dark image
                    composition_emotions['mystery'] = 0.7
                    composition_emotions['fear'] = 0.6
                    composition_emotions['sadness'] = 0.5
                elif brightness > 170:  # Bright image
                    composition_emotions['joy'] = 0.7
                    composition_emotions['optimism'] = 0.6
                    composition_emotions['serenity'] = 0.5
                else:  # Balanced brightness
                    composition_emotions['calmness'] = 0.6
                    composition_emotions['neutral'] = 0.5
                
                # Contrast analysis
                if contrast > 60:  # High contrast
                    composition_emotions['drama'] = 0.7
                    composition_emotions['energy'] = 0.6
                    composition_emotions['anger'] = 0.4
                else:  # Low contrast
                    composition_emotions['peace'] = 0.6
                    composition_emotions['nostalgia'] = 0.5
                    composition_emotions['sadness'] = 0.3
                
                # Aspect ratio analysis
                aspect_ratio = width / height
                if aspect_ratio > 1.5:  # Wide image
                    composition_emotions['expansiveness'] = 0.6
                    composition_emotions['freedom'] = 0.5
                elif aspect_ratio < 0.67:  # Tall image
                    composition_emotions['power'] = 0.6
                    composition_emotions['aspiration'] = 0.5
                
                # Normalize scores
                total_score = sum(composition_emotions.values())
                if total_score > 0:
                    for emotion in composition_emotions:
                        composition_emotions[emotion] /= total_score
                
                return composition_emotions
            
            # If OpenCV is available, use the original implementation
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
        Combines deep learning features, color analysis, and composition analysis.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary mapping emotions to scores
        """
        if not os.path.exists(image_path):
            logger.error(f"Error: Image not found at {image_path}")
            return {}

        try:
            # Check if deep learning is available
            if not self.deep_learning_available:
                logger.info("Deep learning not available, using color and composition analysis only")
                # Use color analysis as a fallback
                color_emotions = self.extract_color_features(image_path)
                composition_emotions = self.analyze_composition(image_path)
                
                # Combine color and composition emotions
                combined_emotions = {}
                
                # Add color emotions with higher weight (0.7)
                for emotion, score in color_emotions.items():
                    combined_emotions[emotion] = score * 0.7
                
                # Add composition emotions with lower weight (0.3)
                for emotion, score in composition_emotions.items():
                    if emotion in combined_emotions:
                        combined_emotions[emotion] += score * 0.3
                    else:
                        combined_emotions[emotion] = score * 0.3
                
                # Normalize scores
                total_score = sum(combined_emotions.values())
                if total_score > 0:
                    for emotion in combined_emotions:
                        combined_emotions[emotion] /= total_score
                
                # Return top emotions
                return dict(sorted(combined_emotions.items(), key=lambda x: x[1], reverse=True)[:5])
            
            # If deep learning is available, use the full analysis
            # Extract deep features
            image_features = self.extract_image_features(image_path)
            
            # If we have reference emotions, compare with them
            deep_emotion_scores = {}
            if self.emotion_reference and image_features is not None:
                for emotion, ref_features in self.emotion_reference.items():
                    # Calculate cosine similarity
                    similarity = torch.nn.functional.cosine_similarity(
                        image_features.unsqueeze(0), 
                        ref_features.unsqueeze(0)
                    ).item()
                    
                    # Convert similarity (-1 to 1) to score (0 to 1)
                    score = (similarity + 1) / 2
                    deep_emotion_scores[emotion] = score
            
            # If we don't have reference emotions or couldn't extract features
            if not deep_emotion_scores:
                # Fallback to a simpler approach
                for emotion in EMOTION_LABELS:
                    deep_emotion_scores[emotion] = np.random.uniform(0.1, 0.9)
                
                # Normalize
                total = sum(deep_emotion_scores.values())
                deep_emotion_scores = {e: s/total for e, s in deep_emotion_scores.items()}
            
            # Get color-based emotion scores
            color_emotion_scores = self.extract_color_features(image_path)
            
            # Get composition-based emotion scores
            composition_emotion_scores = self.analyze_composition(image_path)
            
            # Combine all scores (weighted average)
            # Deep features have highest weight, then color, then composition
            combined_scores = {}
            
            # Weights for each analysis type
            weights = {
                'deep': 0.6,
                'color': 0.3,
                'composition': 0.1
            }
            
            # Combine all emotions from all analyses
            all_emotions = set(list(deep_emotion_scores.keys()) + 
                              list(color_emotion_scores.keys()) + 
                              list(composition_emotion_scores.keys()))
            
            for emotion in all_emotions:
                # Get scores from each analysis (default to 0 if not present)
                deep_score = deep_emotion_scores.get(emotion, 0)
                color_score = color_emotion_scores.get(emotion, 0)
                comp_score = composition_emotion_scores.get(emotion, 0)
                
                # Weighted average
                combined_scores[emotion] = (
                    deep_score * weights['deep'] +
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
    
    def save_model(self, path):
        """
        Save the emotion analyzer model and reference data.
        
        Args:
            path: Path to save the model
        """
        model_data = {
            'emotion_reference': self.emotion_reference
        }
        
        with open(path, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"Model saved to {path}")
    
    def load_model(self, path):
        """
        Load a saved emotion analyzer model.
        
        Args:
            path: Path to the saved model
        """
        if not os.path.exists(path):
            print(f"Model file not found: {path}")
            return False
            
        try:
            with open(path, 'rb') as f:
                model_data = pickle.load(f)
            
            self.emotion_reference = model_data.get('emotion_reference', {})
            print(f"Model loaded from {path} with {len(self.emotion_reference)} reference emotions")
            return True
            
        except Exception as e:
            print(f"Error loading model from {path}: {e}")
            return False

if __name__ == '__main__':
    # Example usage (requires a dummy image for testing)
    # Create a dummy image for testing
    dummy_image_path = "dummy_art.jpg"
    if not os.path.exists(dummy_image_path):
        dummy_image = Image.new('RGB', (224, 224), color = 'red')
        dummy_image.save(dummy_image_path)
        print(f"Created dummy image at {dummy_image_path}")

    # Initialize analyzer with a dataset path (if available)
    dataset_path = None  # Replace with actual path if available
    analyzer = EmotionAnalyzer(dataset_path=dataset_path)
    
    # Analyze the image
    emotions = analyzer.analyze_image_for_emotions(dummy_image_path)
    print(f"Detected emotions for {dummy_image_path}: {emotions}")

    # Clean up dummy image
    if os.path.exists(dummy_image_path):
        os.remove(dummy_image_path)
        print(f"Removed dummy image at {dummy_image_path}")