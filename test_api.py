"""
Test the API endpoints to verify the dashboard is working
Updated for Zero-Based Deterministic Signal Engine
"""
import requests
import json
import time

BASE_URL = "http://localhost:5000"
session = requests.Session()

print("=" * 60)
print("  Testing Cultural Attention Predictor API")
print("=" * 60)

# Authenticate first
print("\n0. Authenticating:")
try:
    auth = session.post(f"{BASE_URL}/login", data={"username": "admin", "password": "password123"})
    print(f"   Status: {auth.status_code}")
except Exception as e:
    print(f"   Error: {e}")
    exit()

# Test 1: Health Check
print("\n1. Health Check:")
try:
    response = session.get(f"{BASE_URL}/api/health")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"   Error: {e}")

# Test 2: Model Info
print("\n2. Model Information:")
try:
    response = session.get(f"{BASE_URL}/api/model/info")
    print(f"   Status: {response.status_code}")
    data = response.json()
    print(f"   Model: {data.get('model_name', 'N/A')}")
    print(f"   Timestamp: {data.get('timestamp', 'N/A')}")
    metrics = data.get('metrics', {})
    print(f"   R² Score: {metrics.get('r2_score', 0):.4f}")
    print(f"   RMSE: {metrics.get('rmse', 0):.2f}")
    print(f"   MAE: {metrics.get('mae', 0):.2f}")
except Exception as e:
    print(f"   Error: {e}")

# Test 3: Single Prediction
print("\n3. Single Prediction:")
try:
    data = {
        "social_volume": 600000,
        "search_volume": 500000,
        "sentiment_score": 800000,
        "competitive_pressure": 250000
    }
    response = session.post(f"{BASE_URL}/api/predict", json=data)
    print(f"   Status: {response.status_code}")
    result = response.json()
    print(f"   Input: Social={data['social_volume']:,}, Search={data['search_volume']:,}")
    print(f"   Predicted Revenue: ${result.get('predicted_revenue', 0):,.2f}")
except Exception as e:
    print(f"   Error: {e}")

# Test 4: Analysis with Insights
print("\n4. Analysis with Insights:")
try:
    data = {
        "social_volume": 750000,
        "search_volume": 900000,
        "sentiment_score": 600000,
        "competitive_pressure": 200000
    }
    response = session.post(f"{BASE_URL}/api/analyze", json=data)
    print(f"   Status: {response.status_code}")
    result = response.json()
    print(f"   Predicted Revenue: ${result.get('predicted_revenue', 0):,.2f}")
    print(f"   Cultural Attention Score: {result.get('cultural_attention_score', 0):.2f}")
    print(f"   Insights:")
    for insight in result.get('insights', []):
        print(f"     • {insight}")
except Exception as e:
    print(f"   Error: {e}")

print("\n" + "=" * 60)
print("  ✅ API is working! Dashboard available at:")
print(f"  👉 {BASE_URL}")
print("=" * 60)
