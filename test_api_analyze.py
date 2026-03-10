"""
End-to-end API Test Suite for Zero-Based Revenue Forecasting Engine
Tests: /api/health, /api/predict, /api/analyze, /api/predict/batch
"""
import requests
import json
import sys

BASE_URL = "http://localhost:5000"
session = requests.Session()

def separator(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def login():
    """Authenticate and establish session"""
    separator("🔐 AUTHENTICATING")
    resp = session.post(f"{BASE_URL}/login", data={
        "username": "admin",
        "password": "password123"
    }, allow_redirects=False)
    if resp.status_code in [200, 302]:
        print("✅ Login successful")
        return True
    else:
        print(f"❌ Login failed: {resp.status_code}")
        return False

def test_health():
    """Test health endpoint"""
    separator("💚 HEALTH CHECK")
    resp = session.get(f"{BASE_URL}/api/health")
    data = resp.json()
    print(f"  Status: {data['status']}")
    print(f"  Model Loaded: {data['model_loaded']}")
    assert data['status'] == 'healthy', "Health check failed!"
    assert data['model_loaded'] == True, "Model not loaded!"
    print("✅ Health check passed")

def test_zero_enforcement():
    """Rule 1: ALL inputs 0 → revenue MUST be exactly 0"""
    separator("🔴 TEST: ZERO ENFORCEMENT")
    payload = {
        "social_volume": 0,
        "search_volume": 0,
        "sentiment_score": 0,
        "competitive_pressure": 0
    }
    resp = session.post(f"{BASE_URL}/api/analyze", 
                        json=payload,
                        headers={"Content-Type": "application/json"})
    data = resp.json()
    
    print(f"  Input: All zeros")
    print(f"  Revenue: ${data['predicted_revenue']:,.2f}")
    print(f"  Score:   {data['cultural_attention_score']:.2f}")
    
    assert data['predicted_revenue'] == 0.0, f"Zero enforcement FAILED! Got ${data['predicted_revenue']}"
    assert data['cultural_attention_score'] == 0.0, f"Score should be 0! Got {data['cultural_attention_score']}"
    print("✅ Zero enforcement passed — Revenue is exactly $0.00")

def test_max_revenue():
    """All inputs at 1M → revenue should equal MAX_REVENUE"""
    separator("🟢 TEST: MAXIMUM REVENUE (All inputs = 1,000,000)")
    payload = {
        "social_volume": 1000000,
        "search_volume": 1000000,
        "sentiment_score": 1000000,
        "competitive_pressure": 1000000
    }
    resp = session.post(f"{BASE_URL}/api/analyze", json=payload)
    data = resp.json()
    
    print(f"  Input: All 1,000,000")
    print(f"  Revenue: ${data['predicted_revenue']:,.2f}")
    print(f"  Score:   {data['cultural_attention_score']:.2f}")
    
    assert round(data['predicted_revenue'], 2) == 10000000.0, \
        f"Max revenue FAILED! Expected $10,000,000 but got ${data['predicted_revenue']:,.2f}"
    assert round(data['cultural_attention_score'], 2) == 100.0, \
        f"Score should be 100! Got {data['cultural_attention_score']}"
    print("✅ Max revenue passed — Revenue = $10,000,000.00")

def test_proportional_scaling():
    """Revenue must scale linearly and proportionally"""
    separator("📈 TEST: PROPORTIONAL SCALING")
    
    test_cases = [
        (100000, "10%"),
        (250000, "25%"),
        (500000, "50%"),
        (750000, "75%"),
        (1000000, "100%"),
    ]
    
    revenues = []
    for val, label in test_cases:
        payload = {
            "social_volume": val,
            "search_volume": val,
            "sentiment_score": val,
            "competitive_pressure": val
        }
        resp = session.post(f"{BASE_URL}/api/analyze", json=payload)
        data = resp.json()
        rev = data['predicted_revenue']
        revenues.append(rev)
        print(f"  {label:>4} ({val:>10,}) → ${rev:>14,.2f}")
    
    # Verify monotonically increasing
    for i in range(1, len(revenues)):
        assert revenues[i] > revenues[i-1], \
            f"Not monotonically increasing! ${revenues[i]:,.2f} <= ${revenues[i-1]:,.2f}"
    
    # Verify linearity: 50% input should yield 50% of max
    expected_half = 5000000.0
    assert round(revenues[2], 2) == expected_half, \
        f"Linearity check failed! 50% input → ${revenues[2]:,.2f} (expected ${expected_half:,.2f})"
    
    print("✅ Proportional scaling passed — Revenue scales linearly")

def test_weighted_signal_score():
    """Verify individual weight contributions"""
    separator("⚖️  TEST: WEIGHTED SIGNAL VERIFICATION")
    
    # Only Social Volume at max → should contribute 30% of max revenue
    tests = [
        ("Social Volume (w=0.30)", {"social_volume": 1000000, "search_volume": 0, "sentiment_score": 0, "competitive_pressure": 0}, 3000000.0),
        ("Search Volume (w=0.35)", {"social_volume": 0, "search_volume": 1000000, "sentiment_score": 0, "competitive_pressure": 0}, 3500000.0),
        ("Sentiment    (w=0.20)", {"social_volume": 0, "search_volume": 0, "sentiment_score": 1000000, "competitive_pressure": 0}, 2000000.0),
        ("Comp Press   (w=0.15)", {"social_volume": 0, "search_volume": 0, "sentiment_score": 0, "competitive_pressure": 1000000}, 1500000.0),
    ]
    
    for label, payload, expected in tests:
        resp = session.post(f"{BASE_URL}/api/analyze", json=payload)
        data = resp.json()
        rev = data['predicted_revenue']
        print(f"  {label} → ${rev:>14,.2f}  (expected ${expected:>14,.2f})")
        assert round(rev, 2) == expected, \
            f"Weight test FAILED for {label}! Got ${rev:,.2f}, expected ${expected:,.2f}"
    
    print("✅ Weighted signal verification passed — All weights correct")

def test_insights_generation():
    """Test that insights are generated correctly based on input thresholds"""
    separator("💡 TEST: INSIGHTS GENERATION")
    
    # Low sentiment → should trigger Reputation Risk
    payload = {
        "social_volume": 500000,
        "search_volume": 500000,
        "sentiment_score": 100000,
        "competitive_pressure": 500000
    }
    resp = session.post(f"{BASE_URL}/api/analyze", json=payload)
    data = resp.json()
    
    print(f"  Revenue: ${data['predicted_revenue']:,.2f}")
    print(f"  Score:   {data['cultural_attention_score']:.2f}")
    print(f"  Insights ({len(data['insights'])}):")
    for insight in data['insights']:
        print(f"    → {insight}")
    
    assert len(data['insights']) > 0, "No insights generated!"
    assert any("Reputation Risk" in i for i in data['insights']), "Missing low-sentiment insight!"
    print("✅ Insights generation passed")

def test_feature_impacts():
    """Test that feature impacts are returned and correctly ordered"""
    separator("🎯 TEST: FEATURE IMPACT ANALYSIS")
    
    payload = {
        "social_volume": 800000,
        "search_volume": 600000,
        "sentiment_score": 400000,
        "competitive_pressure": 200000
    }
    resp = session.post(f"{BASE_URL}/api/analyze", json=payload)
    data = resp.json()
    
    print(f"  Impacts (sorted by contribution):")
    for impact in data['impacts']:
        print(f"    {impact['Feature']:>25}: {impact['Impact']:.4f}")
    
    # Verify sorted descending
    impacts = [i['Impact'] for i in data['impacts']]
    assert impacts == sorted(impacts, reverse=True), "Impacts not sorted correctly!"
    print("✅ Feature impacts passed — Correctly sorted by contribution")

def test_batch_predict():
    """Test batch prediction endpoint"""
    separator("📦 TEST: BATCH PREDICTIONS")
    
    payload = {
        "data": [
            {"social_volume": 0, "search_volume": 0, "sentiment_score": 0, "competitive_pressure": 0},
            {"social_volume": 500000, "search_volume": 500000, "sentiment_score": 500000, "competitive_pressure": 500000},
            {"social_volume": 1000000, "search_volume": 1000000, "sentiment_score": 1000000, "competitive_pressure": 1000000},
        ]
    }
    resp = session.post(f"{BASE_URL}/api/predict/batch", json=payload)
    data = resp.json()
    
    print(f"  Batch count: {data['count']}")
    for i, pred in enumerate(data['predictions']):
        rev = pred['predicted_revenue']
        print(f"  Record {i+1}: ${rev:>14,.2f}")
    
    assert data['count'] == 3, "Wrong batch count!"
    assert data['predictions'][0]['predicted_revenue'] == 0.0, "Zero enforcement failed in batch!"
    assert round(data['predictions'][1]['predicted_revenue'], 2) == 5000000.0, "50% batch scaling failed!"
    assert round(data['predictions'][2]['predicted_revenue'], 2) == 10000000.0, "100% batch scaling failed!"
    print("✅ Batch predictions passed")

def test_single_predict():
    """Test single prediction endpoint"""
    separator("🎯 TEST: SINGLE PREDICT ENDPOINT")
    
    payload = {
        "social_volume": 300000,
        "search_volume": 700000,
        "sentiment_score": 500000,
        "competitive_pressure": 100000
    }
    resp = session.post(f"{BASE_URL}/api/predict", json=payload)
    data = resp.json()
    
    # Manual calculation:
    # signal = (0.3 * 0.30) + (0.7 * 0.35) + (0.5 * 0.20) + (0.1 * 0.15)
    # signal = 0.09 + 0.245 + 0.10 + 0.015 = 0.45
    # revenue = 0.45 * 10,000,000 = $4,500,000
    expected = 4500000.0
    
    print(f"  Revenue: ${data['predicted_revenue']:,.2f}")
    print(f"  Expected: ${expected:,.2f}")
    assert round(data['predicted_revenue'], 2) == expected, \
        f"Single predict failed! Got ${data['predicted_revenue']:,.2f} expected ${expected:,.2f}"
    print("✅ Single predict endpoint passed")

# ─────────────────────── MAIN ───────────────────────
if __name__ == "__main__":
    print("\n" + "🧪 " * 20)
    print("  ZERO-BASED REVENUE ENGINE — FULL API TEST SUITE")
    print("🧪 " * 20)
    
    try:
        if not login():
            print("\n❌ Cannot proceed without authentication")
            sys.exit(1)
        
        test_health()
        test_zero_enforcement()
        test_max_revenue()
        test_proportional_scaling()
        test_weighted_signal_score()
        test_single_predict()
        test_batch_predict()
        test_insights_generation()
        test_feature_impacts()
        
        separator("🏆 FINAL RESULT")
        print("  ✅ ALL 9 TESTS PASSED!")
        print("  Revenue engine is mathematically consistent,")
        print("  zero-enforced, and production-ready.")
        print(f"{'='*60}\n")
        
    except AssertionError as e:
        separator("❌ TEST FAILURE")
        print(f"  {str(e)}")
        sys.exit(1)
    except requests.exceptions.ConnectionError:
        print("\n❌ Cannot connect to server at http://localhost:5000")
        print("   Make sure the server is running: python src/api.py")
        sys.exit(1)
    except Exception as e:
        separator("❌ UNEXPECTED ERROR")
        print(f"  {type(e).__name__}: {str(e)}")
        sys.exit(1)
