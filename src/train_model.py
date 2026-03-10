import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import os
import sys
from model_utils import ModelManager

# Try to import matplotlib
try:
    import matplotlib.pyplot as plt
    PLOTTING_AVAILABLE = True
except ImportError:
    PLOTTING_AVAILABLE = False
    print("Matplotlib not found. Plotting will be skipped.")

# Ensure we can import from src if running from root
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

def load_data(filepath):
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return None
    return pd.read_csv(filepath)

def train_model(data_path='data/dataset.csv'):
    # Load Data
    df = load_data(data_path)
    if df is None:
        print("Dataset not found. Please provide the dataset or generate mock data.")
        return

    print("Data Loaded. Shape:", df.shape)
    
    # Basic Feature Engineering
    # Lag features (yesterday's metrics predict today's outcome)
    df['Social_Volume_Lag1'] = df['Social_Volume'].shift(1)
    df['Search_Volume_Lag1'] = df['Search_Volume'].shift(1)
    df['Sentiment_Lag1'] = df['Sentiment_Score'].shift(1)
    
    # Drop rows with NaN created by shifting
    df = df.dropna()
    
    # Features and Target
    features = ['Social_Volume', 'Search_Volume', 'Sentiment_Score', 'Competitor_Mentions', 
                'Social_Volume_Lag1', 'Search_Volume_Lag1', 'Sentiment_Lag1']
    target = 'Revenue'
    
    X = df[features]
    y = df[target]
    
    # Split Data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, shuffle=True)
    
    # Train Model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Predict
    y_pred = model.predict(X_test)
    
    # Evaluate
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"Model Performance:\nRMSE: {rmse:.2f}\nMAE: {mae:.2f}\nR2 Score: {r2:.4f}")
    
    # Save Feature Importance
    importance = pd.DataFrame({
        'Feature': features,
        'Importance': model.feature_importances_
    }).sort_values(by='Importance', ascending=False)
    
    print("\nFeature Importance:")
    print(importance)
    
    # Save the trained model
    model_manager = ModelManager()
    metrics = {
        'rmse': float(rmse),
        'mae': float(mae),
        'r2_score': float(r2),
        'test_size': len(y_test),
        'train_size': len(y_train),
        'feature_importance': importance.to_dict(orient='records')
    }
    model_manager.save_model(model, features, metrics)
    print("\n✓ Model saved successfully!")
    
    # Plot (Optional - could save to file)
    if PLOTTING_AVAILABLE:
        try:
            plt.figure(figsize=(10, 6))
            plt.plot(y_test.values, label='Actual Revenue')
            plt.plot(y_pred, label='Predicted Revenue')
            plt.title('Actual vs Predicted Business Metrics')
            plt.legend()
            plt.savefig('data/prediction_plot.png')
            print("Prediction plot saved to data/prediction_plot.png")
        except Exception as e:
            print(f"Could not save plot: {e}")
    else:
        print("Skipping plot generation as matplotlib is not installed.")

if __name__ == "__main__":
    train_model()
