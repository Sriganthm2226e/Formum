import requests
import sys

BASE_URL = "http://localhost:5000"

def test_zero_enforcement():
    print("\n[Test 1] Testing Zero Enforcement...")
    payload = {
        "social_volume": 0,
        "search_volume": 0,
        "sentiment_score": 0,
        "competitive_pressure": 0
    }
    # Note: Need login session if using @login_required. 
    # For testing, I'll temporarily disable login_required in api.py if needed, 
    # but I can also just mock the behavior in a separate script or use requests.Session()
    # Actually, let's just use the Predictor class directly for logic testing.
    pass

if __name__ == "__main__":
    from src.predict import CulturalAttentionPredictor
    predictor = CulturalAttentionPredictor()
    
    # Rule 1 & Zero Enforcement
    rev_zero = predictor.predict_single(0, 0, 0, 0)
    print(f"Zero Input Revenue: ${rev_zero:,.2f}")
    assert rev_zero == 0.0, "Zero enforcement failed!"
    
    # Rule 3 & 4: Scaling and Range
    rev_max = predictor.predict_single(1000000, 1000000, 1000000, 1000000)
    print(f"Max Input (1M each) Revenue: ${rev_max:,.2f}")
    # Max signal score = (1*0.3 + 1*0.35 + 1*0.2 + 1*0.15) = 1.0
    # Expected = 1.0 * MAX_REVENUE (default 10M)
    assert round(rev_max, 2) == 10000000.0, f"Max scaling failed! Got {rev_max}"
    
    # Proportional scaling
    rev_half = predictor.predict_single(500000, 500000, 500000, 500000)
    print(f"Half Input (500k each) Revenue: ${rev_half:,.2f}")
    assert round(rev_half, 2) == 5000000.0, f"Half scaling failed! Got {rev_half}"

    print("\n✅ ALL BACKEND LOGIC TESTS PASSED!")
