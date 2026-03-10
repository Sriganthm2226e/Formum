"""
Quick verification that the dashboard is accessible
"""
import requests
import time

print("\n" + "="*70)
print("  🚀 CULTURAL ATTENTION PREDICTOR - DASHBOARD STATUS")
print("="*70 + "\n")

# Give server a moment to fully start
time.sleep(1)

BASE_URL = "http://localhost:5000"

try:
    # Test health endpoint
    response = requests.get(f"{BASE_URL}/api/health", timeout=5)
    if response.status_code == 200:
        data = response.json()
        print("✅ SERVER STATUS: RUNNING")
        print(f"✅ MODEL LOADED: {'Yes' if data.get('model_loaded') else 'No'}")
        print(f"\n🌐 DASHBOARD URL: {BASE_URL}")
        print("\n" + "="*70)
        print("  📋 INSTRUCTIONS:")
        print("="*70)
        print("\n  1. Open your web browser (Chrome, Firefox, Edge, Safari)")
        print(f"\n  2. Navigate to: {BASE_URL}")
        print("\n  3. You'll see the Cultural Attention Predictor dashboard!")
        print("\n  4. Enter your metrics and click 'Predict Revenue'")
        print("\n" + "="*70)
        print("  🎯 WHAT YOU'LL SEE:")
        print("="*70)
        print("\n  • Modern dark theme with purple-blue gradients")
        print("  • Interactive prediction form")
        print("  • Visual sentiment slider")
        print("  • Instant revenue predictions")
        print("  • Automated business insights")
        print("  • Model performance metrics")
        print("\n" + "="*70)
        print("  ✨ THE DASHBOARD IS READY!")
        print("="*70 + "\n")
    else:
        print(f"⚠️  Server responded with status: {response.status_code}")
        
except requests.exceptions.ConnectionError:
    print("❌ Cannot connect to server. Make sure it's running:")
    print("   python src/api.py")
except Exception as e:
    print(f"❌ Error: {e}")
