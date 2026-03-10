import pickle
import os
import json
from datetime import datetime

class ModelManager:
    """Handles model persistence and metadata management"""
    
    def __init__(self, models_dir='models'):
        self.models_dir = models_dir
        os.makedirs(models_dir, exist_ok=True)
    
    def save_model(self, model, features, metrics, model_name='cultural_attention_model'):
        """
        Save trained model with metadata
        
        Args:
            model: Trained sklearn model
            features: List of feature names used
            metrics: Dictionary of evaluation metrics
            model_name: Name for the saved model
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        model_filename = f"{model_name}_{timestamp}.pkl"
        model_path = os.path.join(self.models_dir, model_filename)
        
        # Save model
        with open(model_path, 'wb') as f:
            pickle.dump(model, f)
        
        # Save metadata
        metadata = {
            'model_name': model_name,
            'timestamp': timestamp,
            'features': features,
            'metrics': metrics,
            'model_file': model_filename
        }
        
        metadata_path = os.path.join(self.models_dir, f"{model_name}_{timestamp}_metadata.json")
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=4)
        
        # Update latest model symlink
        latest_path = os.path.join(self.models_dir, f"{model_name}_latest.pkl")
        latest_metadata_path = os.path.join(self.models_dir, f"{model_name}_latest_metadata.json")
        
        # Copy to latest
        with open(model_path, 'rb') as src, open(latest_path, 'wb') as dst:
            dst.write(src.read())
        
        with open(metadata_path, 'r') as src, open(latest_metadata_path, 'w') as dst:
            dst.write(src.read())
        
        print(f"Model saved to {model_path}")
        print(f"Metadata saved to {metadata_path}")
        
        return model_path, metadata_path
    
    def load_model(self, model_name='cultural_attention_model', version='latest'):
        """
        Load a saved model
        
        Args:
            model_name: Name of the model to load
            version: 'latest' or specific timestamp
        
        Returns:
            model, metadata
        """
        if version == 'latest':
            model_path = os.path.join(self.models_dir, f"{model_name}_latest.pkl")
            metadata_path = os.path.join(self.models_dir, f"{model_name}_latest_metadata.json")
        else:
            model_path = os.path.join(self.models_dir, f"{model_name}_{version}.pkl")
            metadata_path = os.path.join(self.models_dir, f"{model_name}_{version}_metadata.json")
        
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found at {model_path}")
        
        # Load model
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
        
        # Load metadata
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
        
        print(f"Model loaded from {model_path}")
        return model, metadata
    
    def list_models(self):
        """List all saved models"""
        if not os.path.exists(self.models_dir):
            return []
        
        models = []
        for filename in os.listdir(self.models_dir):
            if filename.endswith('_metadata.json') and 'latest' not in filename:
                metadata_path = os.path.join(self.models_dir, filename)
                with open(metadata_path, 'r') as f:
                    metadata = json.load(f)
                models.append(metadata)
        
        return sorted(models, key=lambda x: x['timestamp'], reverse=True)
