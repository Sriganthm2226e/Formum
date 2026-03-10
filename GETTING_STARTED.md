# 🚀 Getting Started - Cultural Attention Predictor

## ⚡ Quick Start (3 Commands)

### Option 1: Automated Setup
```bash
python quickstart.py
```
This will automatically:
- Generate sample data
- Train the ML model
- Make example predictions
- Show you how to launch the dashboard

### Option 2: Manual Setup
```bash
# Step 1: Generate data (optional - already done!)
python src/generate_data.py

# Step 2: Train model (already done!)
python src/train_model.py

# Step 3: Launch dashboard
python src/api.py
```

Then open your browser to: **http://localhost:5000**

## 🎯 What You Can Do Now

### 1️⃣ Use the Web Dashboard (Easiest)
```bash
python src/api.py
```
- Open http://localhost:5000 in your browser
- Enter your business metrics
- Get instant revenue predictions
- View automated insights

### 2️⃣ Use the Python API
```python
from src.predict import CulturalAttentionPredictor

predictor = CulturalAttentionPredictor()
revenue = predictor.predict_single(
    social_volume=600,
    search_volume=1300,
    sentiment_score=0.5,
    competitor_mentions=250
)
print(f"Predicted Revenue: ${revenue:,.2f}")
```

### 3️⃣ Use the REST API
```bash
# Start the server
python src/api.py

# In another terminal, make a request
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{"social_volume": 600, "search_volume": 1300, "sentiment_score": 0.5, "competitor_mentions": 250}'
```

## 📊 Current Status

✅ **Data Generated**: 365 days of sample data in `data/dataset.csv`  
✅ **Model Trained**: Random Forest model saved in `models/`  
✅ **Predictions Ready**: Test predictions created in `data/predictions.csv`  
✅ **API Ready**: Flask server ready to launch  
✅ **Dashboard Ready**: Web UI ready at port 5000  

## 🎨 Dashboard Features

When you launch the dashboard, you'll see:
- 📊 **Interactive Form** - Enter your metrics with real-time validation
- 💰 **Revenue Predictions** - Instant forecasts displayed beautifully
- 💡 **Business Insights** - Automated recommendations based on your data
- 🤖 **Model Metrics** - Performance statistics (R², RMSE, MAE)
- 🎯 **Sentiment Indicator** - Visual sentiment score slider
- ✨ **Modern UI** - Dark theme with smooth animations

## 📈 Example Predictions

Based on the trained model, here are some example predictions:

| Social Volume | Search Volume | Sentiment | Competitor Mentions | Predicted Revenue |
|--------------|---------------|-----------|---------------------|-------------------|
| 600          | 1300          | 0.5       | 250                 | ~$15,235          |
| 700          | 1400          | 0.6       | 230                 | ~$16,123          |
| 500          | 1200          | 0.3       | 300                 | ~$14,567          |

## 🔄 Using Your Own Data

1. **Prepare your CSV** with these columns:
   ```
   Date, Social_Volume, Search_Volume, Sentiment_Score, Competitor_Mentions, Revenue
   ```

2. **Place it in the data folder**:
   ```bash
   # Copy your file
   copy your_data.csv data/my_data.csv
   ```

3. **Retrain the model**:
   ```python
   # Edit src/train_model.py line 26 to:
   train_model(data_path='data/my_data.csv')
   
   # Then run:
   python src/train_model.py
   ```

4. **Use the new model**:
   The prediction service automatically uses the latest trained model!

## 🎯 Next Steps

### For Business Users
1. Launch the dashboard: `python src/api.py`
2. Open http://localhost:5000
3. Start making predictions!

### For Developers
1. Check out `API_EXAMPLES.md` for integration examples
2. Read `USAGE_GUIDE.md` for detailed documentation
3. Customize the model in `src/train_model.py`

### For Production Deployment
1. Set up a production WSGI server (gunicorn, waitress)
2. Configure environment variables
3. Deploy to cloud (AWS, Azure, GCP)
4. Set up monitoring and logging

## 📚 Documentation

- **README.md** - Project overview and features
- **USAGE_GUIDE.md** - Comprehensive usage instructions
- **API_EXAMPLES.md** - API integration examples
- **PROJECT_SUMMARY.md** - Complete project summary

## 🎉 You're All Set!

Everything is ready to go. Just run:

```bash
python src/api.py
```

And start predicting! 🚀

---

**Questions?** Check the documentation or examine the well-commented source code.
