# Cultural Attention Predictor - Usage Guide

## 🎯 Overview
This ML solution predicts business outcomes (revenue) based on cultural attention metrics from social media and search data. It's designed for clients without ML expertise to easily deploy and use.

## 📋 Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Generate Sample Data (Optional)
If you don't have your own dataset, generate sample data:
```bash
python src/generate_data.py
```
This creates `data/dataset.csv` with 365 days of synthetic data.

### 3. Train the Model
```bash
python src/train_model.py
```
This will:
- Load the dataset
- Engineer features (lag variables, etc.)
- Train a Random Forest model
- Evaluate performance (RMSE, MAE, R² Score)
- Save the trained model to `models/` directory
- Generate a prediction plot in `data/prediction_plot.png`

**Expected Output:**
```
Model Performance:
RMSE: 523.45
MAE: 412.33
R2 Score: 0.9876

Feature Importance:
                    Feature  Importance
0           Search_Volume    0.456789
1     Search_Volume_Lag1    0.234567
...

✓ Model saved successfully!
```

### 4. Make Predictions

#### Option A: Command Line
```bash
python src/predict.py
```
This runs example predictions and shows how to use the predictor.

#### Option B: Python API
```python
from src.predict import CulturalAttentionPredictor

# Initialize predictor
predictor = CulturalAttentionPredictor()

# Single prediction
revenue = predictor.predict_single(
    social_volume=600,
    search_volume=1300,
    sentiment_score=0.5,
    competitor_mentions=250
)
print(f"Predicted Revenue: ${revenue:,.2f}")
```

#### Option C: Web Dashboard (Recommended for Non-Technical Users)
```bash
python src/api.py
```
Then open your browser to: **http://localhost:5000**

The dashboard provides:
- 📊 Interactive prediction form
- 📈 Real-time results visualization
- 💡 Business insights and recommendations
- 🤖 Model performance metrics

### 5. REST API Usage

Start the API server:
```bash
python src/api.py
```

#### Endpoints:

**Health Check**
```bash
GET http://localhost:5000/api/health
```

**Model Information**
```bash
GET http://localhost:5000/api/model/info
```

**Single Prediction**
```bash
POST http://localhost:5000/api/predict
Content-Type: application/json

{
    "social_volume": 600,
    "search_volume": 1300,
    "sentiment_score": 0.5,
    "competitor_mentions": 250
}
```

**Batch Predictions**
```bash
POST http://localhost:5000/api/predict/batch
Content-Type: application/json

{
    "data": [
        {
            "social_volume": 600,
            "search_volume": 1300,
            "sentiment_score": 0.5,
            "competitor_mentions": 250
        },
        {
            "social_volume": 700,
            "search_volume": 1400,
            "sentiment_score": 0.6,
            "competitor_mentions": 230
        }
    ]
}
```

**Analysis with Insights**
```bash
POST http://localhost:5000/api/analyze
Content-Type: application/json

{
    "social_volume": 600,
    "search_volume": 1300,
    "sentiment_score": 0.5,
    "competitor_mentions": 250
}
```

## 📊 Using Your Own Data

### Data Format
Your CSV file should have these columns:
- `Date`: Date of observation (YYYY-MM-DD)
- `Social_Volume`: Number of social media mentions
- `Search_Volume`: Number of search queries
- `Sentiment_Score`: Sentiment score (-1 to 1, where -1 is negative, 1 is positive)
- `Competitor_Mentions`: Number of competitor mentions
- `Revenue`: Actual revenue (target variable for training)

### Example CSV:
```csv
Date,Social_Volume,Search_Volume,Sentiment_Score,Competitor_Mentions,Revenue
2023-01-01,550,1250,0.45,280,15234.56
2023-01-02,620,1320,0.52,265,16123.45
2023-01-03,580,1290,0.38,295,14987.23
```

### Training with Your Data
1. Place your CSV file in the `data/` directory
2. Update the path in `src/train_model.py` if needed:
   ```python
   train_model(data_path='data/your_dataset.csv')
   ```
3. Run: `python src/train_model.py`

## 🔧 Customization

### Adjust Model Parameters
Edit `src/train_model.py`:
```python
# Change number of trees
model = RandomForestRegressor(n_estimators=200, random_state=42)

# Add more features
features = ['Social_Volume', 'Search_Volume', 'Sentiment_Score', 
            'Competitor_Mentions', 'Social_Volume_Lag1', 
            'Search_Volume_Lag1', 'Sentiment_Lag1',
            'Your_Custom_Feature']
```

### Add More Lag Features
```python
# 7-day lag
df['Social_Volume_Lag7'] = df['Social_Volume'].shift(7)
```

### Try Different Models
```python
from sklearn.ensemble import GradientBoostingRegressor
from xgboost import XGBRegressor

# Gradient Boosting
model = GradientBoostingRegressor(n_estimators=100, random_state=42)

# XGBoost
model = XGBRegressor(n_estimators=100, random_state=42)
```

## 📈 Understanding the Metrics

### R² Score (Coefficient of Determination)
- **Range**: 0 to 1 (higher is better)
- **Meaning**: Proportion of variance in revenue explained by the model
- **Good**: > 0.7
- **Excellent**: > 0.9

### RMSE (Root Mean Squared Error)
- **Meaning**: Average prediction error in revenue units
- **Lower is better**
- Compare to your average revenue to assess significance

### MAE (Mean Absolute Error)
- **Meaning**: Average absolute prediction error
- **Lower is better**
- More interpretable than RMSE

## 🎯 Business Insights

The system automatically provides insights based on your metrics:

- **Sentiment Analysis**: Alerts on negative sentiment
- **Engagement Monitoring**: Flags low social media activity
- **Competitive Intelligence**: Warns about high competitor activity
- **Cultural Attention Score**: Composite metric combining all factors

## 🔄 Retraining the Model

As you collect more data:
1. Append new data to your CSV file
2. Re-run: `python src/train_model.py`
3. The new model will be saved with a timestamp
4. The API automatically uses the latest model

## 📁 Project Structure

```
Forum/
├── data/                      # Data directory
│   ├── dataset.csv           # Training data
│   └── predictions.csv       # Prediction outputs
├── models/                    # Saved models
│   ├── cultural_attention_model_latest.pkl
│   └── cultural_attention_model_latest_metadata.json
├── src/                       # Source code
│   ├── generate_data.py      # Data generation
│   ├── train_model.py        # Model training
│   ├── predict.py            # Prediction service
│   ├── model_utils.py        # Model management
│   └── api.py                # Flask API
├── templates/                 # Web templates
│   └── dashboard.html        # Dashboard UI
├── static/                    # Static assets
│   └── style.css             # Dashboard styling
├── requirements.txt           # Python dependencies
├── README.md                  # Project overview
└── USAGE_GUIDE.md            # This file
```

## 🐛 Troubleshooting

### "No trained model found"
**Solution**: Run `python src/train_model.py` first

### "Dataset not found"
**Solution**: Generate data with `python src/generate_data.py` or provide your own CSV

### API won't start
**Solution**: Check if port 5000 is available, or change the port in `src/api.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8080)
```

### Poor model performance
**Solutions**:
- Collect more training data
- Add more features
- Try different models (XGBoost, Gradient Boosting)
- Tune hyperparameters

## 💡 Best Practices

1. **Regular Retraining**: Retrain monthly with new data
2. **Monitor Performance**: Track prediction accuracy over time
3. **Feature Engineering**: Experiment with new features
4. **Data Quality**: Ensure clean, consistent data
5. **Validation**: Compare predictions with actual outcomes

## 🤝 Support

For issues or questions:
1. Check this guide
2. Review the code comments
3. Examine the example outputs
4. Test with sample data first

## 📝 License

This solution is provided as-is for business analytics purposes.
