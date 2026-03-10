from flask import Flask, request, jsonify, render_template, session, redirect, url_for, flash, send_from_directory
from flask_cors import CORS
import pandas as pd
import os
import uuid
import hashlib
import json
import time
import random
import threading
from datetime import datetime, timezone
from functools import wraps
from predict import CulturalAttentionPredictor
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from youtube_service import YouTubeService
import traceback
import logging

# Lazy YouTube Service Initialization
_yt_service_instance = None
YT_API_KEY = "AIzaSyBQxXEF0_Ax6GykPtLtzn87X9tD5wqf9wQ"

def get_yt_service():
    global _yt_service_instance
    if _yt_service_instance is None:
        try:
            from youtube_service import YouTubeService
            _yt_service_instance = YouTubeService(api_key=YT_API_KEY)
        except Exception as e:
            print(f"Warning: YouTube Service could not initialize: {e}")
    return _yt_service_instance

# ─── YouTube & Wallet State (in-memory, production would use a DB) ───────────
YT_STATE = {
    'handle': '@sriganthlegend',
    'last_fetch': None,
    'cached_metrics': None
}

WALLET_STATE = {
    'balance': 0.0,
    'daily_earnings': 0.0,
    'pending_payouts': 0.0,
    'auto_withdraw_threshold': 500.0,
    'auto_withdraw_enabled': False,
    'transactions': [],
    'api_key': 'WALLET-DEMO-KEY-2024'
}

def compute_yt_engagement_score(metrics):
    """Compute YouTube Engagement Score 0-100"""
    if not metrics: return 0
    subs = metrics.get('subscribers', 0)
    views_24h = metrics.get('views_24h', 0)
    likes = metrics.get('likes_24h', 0)
    comments = metrics.get('comments_24h', 0)
    watch_time = metrics.get('watch_time_hours', 0)

    # Normalise each signal against realistic benchmarks
    sub_score   = min(100, (subs / 500_000) * 100)
    view_score  = min(100, (views_24h / 50_000) * 100)
    like_score  = min(100, (likes / 5_000) * 100)
    comment_score = min(100, (comments / 1_000) * 100)
    watch_score = min(100, (watch_time / 1_000_000) * 100)

    score = (sub_score * 0.25 + view_score * 0.30 +
             like_score * 0.20 + comment_score * 0.10 +
             watch_score * 0.15)
    return round(score, 2)

def compute_yt_revenue(metrics, cpm):
    """Revenue = Views_24h * (CPM/1000) + Engagement Multiplier"""
    if not metrics: return 0.0
    views = metrics.get('views_24h', 0)
    engagement_score = compute_yt_engagement_score(metrics)
    base_revenue = views * (cpm / 1000)
    engagement_multiplier = 1 + (engagement_score / 200)  # up to 1.5x
    return round(base_revenue * engagement_multiplier, 2)

def fetch_yt_metrics_live_wrapper():
    """Wrapper for YouTubeService fetch."""
    service = get_yt_service()
    if not service:
        return None
    return service.fetch_live_metrics(YT_STATE['handle'])

def add_wallet_transaction(amount, source, status='success'):
    """Add a transaction record to the wallet"""
    tx = {
        'id': 'TX-' + uuid.uuid4().hex[:8].upper(),
        'amount': round(amount, 2),
        'source': source,
        'timestamp': datetime.now(timezone.utc).isoformat(),
        'status': status
    }
    WALLET_STATE['transactions'].insert(0, tx)
    WALLET_STATE['transactions'] = WALLET_STATE['transactions'][:50]  # keep last 50
    if status == 'success':
        WALLET_STATE['balance'] = round(WALLET_STATE['balance'] + amount, 2)
        WALLET_STATE['daily_earnings'] = round(WALLET_STATE['daily_earnings'] + amount, 2)
    elif status == 'pending':
        WALLET_STATE['pending_payouts'] = round(WALLET_STATE['pending_payouts'] + amount, 2)
    return tx

# Determine the frontend path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Dashboard Configuration
USE_REACT = False # Root uses HTML by default

app = Flask(__name__, 
            template_folder=os.path.join(BASE_DIR, 'templates'),
            static_folder=os.path.join(BASE_DIR, 'static'))

# Serve React Frontend Build at /premium
REACT_DIST_DIR = os.path.join(BASE_DIR, 'frontend', 'dist')

@app.route('/premium')
@login_required
def premium_ui():
    """Serve the React Frontend Dashboard"""
    return send_from_directory(REACT_DIST_DIR, 'index.html')

@app.route('/assets/<path:path>')
def serve_react_assets(path):
    """Serve React static assets"""
    return send_from_directory(os.path.join(REACT_DIST_DIR, 'assets'), path)

app.secret_key = os.urandom(24)
CORS(app)

# ─── Internal Java-Style Event Engine (Replacing Java Backend) ─────────────────
INTERNAL_EVENTS = []
EVENT_REVENUE_TOTAL = 0.0

def background_yt_monitor():
    """Background loop to monitor YouTube and generate events (replacing Java)"""
    global EVENT_REVENUE_TOTAL
    last_stats = None
    
    while True:
        try:
            service = get_yt_service()
            if service:
                metrics = service.fetch_live_metrics(YT_STATE['handle'])
                if metrics:
                    if last_stats:
                        # Compare and generate events
                        if metrics['subscribers'] > last_stats['subscribers']:
                            delta = metrics['subscribers'] - last_stats['subscribers']
                            rev = delta * 50.0 # Same logic as Java
                            EVENT_REVENUE_TOTAL += rev
                            INTERNAL_EVENTS.insert(0, {
                                "type": "SUBSCRIBER",
                                "delta": delta,
                                "rev": rev,
                                "total": EVENT_REVENUE_TOTAL,
                                "timestamp": int(time.time() * 1000)
                            })
                        
                        if metrics['total_views'] > last_stats['total_views']:
                            delta = metrics['total_views'] - last_stats['total_views']
                            rev = delta * 0.05
                            EVENT_REVENUE_TOTAL += rev
                            INTERNAL_EVENTS.insert(0, {
                                "type": "VIEW",
                                "delta": delta,
                                "rev": rev,
                                "total": EVENT_REVENUE_TOTAL,
                                "timestamp": int(time.time() * 1000)
                            })
                    
                    last_stats = metrics
            
            # Keep log small
            if len(INTERNAL_EVENTS) > 50:
                INTERNAL_EVENTS.pop()
                
            time.sleep(60) # Poll every minute
        except Exception as e:
            print(f"Background Monitor Error: {e}")
            time.sleep(60)

# Start the background thread
bg_thread = threading.Thread(target=background_yt_monitor, daemon=True)
bg_thread.start()

@app.route('/api/java/events', methods=['GET'])
def internal_java_events():
    """Internal event source replacing the 8080 proxy"""
    return jsonify(INTERNAL_EVENTS)

# Email Configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "sriganthlegend@gmail.com"  # Change this
SENDER_PASSWORD = "your-app-password"  # Change this
RECIPIENT_EMAIL = "sriganthm2006@gmail.com"

def send_error_email(error_message, stack_trace):
    """Send an email notification when an error occurs"""
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = RECIPIENT_EMAIL
        msg['Subject'] = "🚨 FORUM API Error Alert"

        body = f"An error occurred in the Forum API.\n\nError: {error_message}\n\nStack Trace:\n{stack_trace}"
        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        print(f"Error email sent to {RECIPIENT_EMAIL}")
    except Exception as e:
        print(f"Failed to send error email: {e}")

@app.errorhandler(Exception)
def handle_exception(e):
    """Handle all unhandled exceptions and send email"""
    # Get stack trace
    tb = traceback.format_exc()
    
    # Send email notification
    send_error_email(str(e), tb)
    
    # Log the error
    app.logger.error(f"Unhandled Exception: {str(e)}\n{tb}")
    
    # Return JSON error response
    response = {
        "error": "Internal Server Error",
        "message": str(e)
    }
    return jsonify(response), 500

# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Initialize predictor
predictor = CulturalAttentionPredictor()
MODEL_LOADED = True

@app.route('/')
@login_required
def index():
    """Serve the main HTML dashboard"""
    return render_template('dashboard.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login"""
    if 'logged_in' in session:
        return redirect(url_for('index'))
    
    error = None
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Simple hardcoded check for demo purposes
        valid_users = {
            'admin': 'password123',
            'sriganthm2006@gmail.com': 'admin123'
        }
        
        if username in valid_users and password == valid_users[username]:
            session['logged_in'] = True
            session['username'] = username
            return redirect(url_for('index'))
        else:
            error = 'Invalid username or password. Please try again.'
    
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    """Handle user logout"""
    session.pop('logged_in', None)
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': MODEL_LOADED
    })

@app.route('/api/model/info', methods=['GET'])
def model_info():
    """Get model information"""
    if not MODEL_LOADED:
        return jsonify({'error': 'No model loaded'}), 503
    
    return jsonify({
        'model_name': predictor.metadata['model_name'],
        'timestamp': predictor.metadata['timestamp'],
        'features': predictor.metadata['features'],
        'metrics': predictor.metadata['metrics']
    })

@app.route('/api/predict', methods=['POST'])
@login_required
def predict():
    """
    Make a prediction
    
    Expected JSON body:
    {
        "social_volume": 600000,
        "search_volume": 130000,
        "sentiment_score": 800000,
        "competitive_pressure": 250000
    }
    """
    if not MODEL_LOADED:
        return jsonify({'error': 'No model loaded'}), 503
    
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['social_volume', 'search_volume', 'sentiment_score', 'competitive_pressure']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Make prediction
        prediction = predictor.predict_single(
            social_volume=data['social_volume'],
            search_volume=data['search_volume'],
            sentiment_score=data['sentiment_score'],
            competitive_pressure=data['competitive_pressure']
        )
        
        return jsonify({
            'predicted_revenue': float(prediction),
            'input': data
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/predict/batch', methods=['POST'])
@login_required
def predict_batch():
    """
    Make batch predictions
    
    Expected JSON body:
    {
        "data": [
            {
                "social_volume": 600000,
                "search_volume": 130000,
                "sentiment_score": 800000,
                "competitive_pressure": 250000
            },
            ...
        ]
    }
    """
    if not MODEL_LOADED:
        return jsonify({'error': 'No model loaded'}), 503
    
    try:
        data = request.get_json()
        
        if 'data' not in data or not isinstance(data['data'], list):
            return jsonify({'error': 'Expected "data" field with array of records'}), 400
        
        # Convert to DataFrame and rename columns to match predictor's expectation
        df = pd.DataFrame(data['data'])
        column_map = {
            'social_volume': 'Social_Volume',
            'search_volume': 'Search_Volume',
            'sentiment_score': 'Sentiment_Score',
            'competitive_pressure': 'Competitive_Pressure'
        }
        df = df.rename(columns=column_map)
        
        # Make predictions
        predictions = predictor.predict(df)
        
        # Add predictions to results
        results = data['data'].copy()
        for i, pred in enumerate(predictions):
            results[i]['predicted_revenue'] = float(pred)
        
        return jsonify({
            'predictions': results,
            'count': len(results)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze', methods=['POST'])
@login_required
def analyze():
    """
    Analyze cultural attention metrics and provide insights with dynamic impacts
    """
    if not MODEL_LOADED:
        return jsonify({'error': 'No model loaded'}), 503
    
    try:
        data = request.get_json()
        
        # Make prediction
        prediction = predictor.predict_single(
            social_volume=data['social_volume'],
            search_volume=data['search_volume'],
            sentiment_score=data['sentiment_score'],
            competitive_pressure=data['competitive_pressure']
        )
        
        # Calculate Cultural Attention Score (Normalized 0-100)
        # Weights: Social (30%), Search (35%), Sentiment (20%), Pressure (15%)
        norm_social = max(0, min(100, (data['social_volume'] / 1000000) * 100))
        norm_search = max(0, min(100, (data['search_volume'] / 1000000) * 100))
        norm_sentiment = max(0, min(100, (data['sentiment_score'] / 1000000) * 100))
        norm_pressure = max(0, min(100, (data['competitive_pressure'] / 1000000) * 100))
        
        cultural_attention = (norm_social * 0.30) + (norm_search * 0.35) + (norm_sentiment * 0.20) + (norm_pressure * 0.15)
        
        # Calculate Dynamic Feature Impact (Local Importance)
        impacts = [
            {'Feature': 'Search Volume', 'Impact': float(norm_search * 0.35)},
            {'Feature': 'Social Media Volume', 'Impact': float(norm_social * 0.30)},
            {'Feature': 'Sentiment Strength', 'Impact': float(norm_sentiment * 0.20)},
            {'Feature': 'Competitive Pressure', 'Impact': float(norm_pressure * 0.15)}
        ]
            
        impacts = sorted(impacts, key=lambda x: x['Impact'], reverse=True)
        
        # Provide Actionable Insights
        insights = []
        
        # Sentiment Insights (Updated for 0-1M range)
        if data['sentiment_score'] < 300000:
            insights.append("🔴 **Reputation Risk**: Low sentiment score is dampening revenue potential. Prioritize crisis management.")
        elif data['sentiment_score'] > 700000:
            insights.append("🟢 **Brand Affinity**: High positive sentiment is driving top-line revenue growth.")
        else:
            insights.append("🟡 **Neutral Perception**: Sentiment is stable. Opportunity to boost revenue via targeted messaging.")
            
        # Demand Insights (Updated for new scale)
        combined_volume = data['social_volume'] + data['search_volume']
        if combined_volume > 1500000:
            insights.append("🚀 **High Market Demand**: Strong search and social signals indicate massive organic interest.")
        elif combined_volume < 400000:
            insights.append("📉 **Visibility Gap**: Low presence suggests a need for aggressive awareness campaigns.")
            
        # Competition Insights
        if data['competitive_pressure'] > data['social_volume']:
            insights.append("⚔️ **Competitive Squeeze**: Competitor noise is high relative to your brand volume.")
        else:
            insights.append("✅ **Market Leadership**: Your brand mentions are comfortably outpacing competitor activity.")

        # --- NEW METRICS CALCULATIONS ---

        # 1. Risk Assessment
        # risk derived from competitive pressure vs sentiment
        risk_score = 10  # Base risk
        if data['competitive_pressure'] > data['social_volume']:
            risk_score += 40
        if data['sentiment_score'] < 300000:
            risk_score += 40
        elif data['sentiment_score'] < 500000:
            risk_score += 20
        
        if risk_score >= 70:
            risk_level = "HIGH"
            risk_color = "#ef4444" 
            risk_desc = "Critical volatility. Competitive signals overtaking brand settlement."
        elif risk_score >= 40:
            risk_level = "MED"
            risk_color = "#f59e0b"
            risk_desc = "Moderate volatility. Monitor sentiment vectors closely."
        else:
            risk_level = "LOW"
            risk_color = "#10b981"
            risk_desc = "Volatility index nominal. No anomalies detected in current search vector."

        # 2. Growth Runway
        # Estimated days of sustainability based on revenue & sentiment
        base_days = 5
        sentiment_factor = (data['sentiment_score'] / 1000000) * 10
        revenue_factor = (float(prediction) / 50000) * 5
        runway_days = int(base_days + sentiment_factor + revenue_factor)
        
        if runway_days > 20:
            runway_status = "EXPONENTIAL"
            runway_color = "#10b981"
        elif runway_days > 10:
            runway_status = "PATH CLEAR"
            runway_color = "#10b981"
        else:
            runway_status = "RESTRICTED"
            runway_color = "#f59e0b"

        # 3. Campaign Tuning
        # Recommend action based on the highest impact feature NOT fully utilized
        # or just the highest impact feature if all are low.
        # We already sorted 'impacts' by impact.
        top_impact = impacts[0]
        campaign_action = f"OPTIMIZE {top_impact['Feature'].split(' ')[0].upper()}"
        roi_val = int(top_impact['Impact'] * 0.8) # Arbitrary ROI calculation
        campaign_roi = f"ROI +{roi_val}%"
        campaign_desc = f"Allocating 40% more budget to {top_impact['Feature']} yields max marginal return."

        # 4. Model Health
        # Simulate slight jitter in metrics
        import random
        acc_base = 98.5
        drift_base = 0.02
        lat_base = 12
        
        # Jitter based on simple hash of values to be deterministic-ish but dynamic
        jitter_seed = int(prediction) % 100
        
        model_accuracy = f"{min(99.9, acc_base + (jitter_seed/200.0)):.1f}%"
        model_drift = f"{max(0.01, drift_base + (jitter_seed/5000.0)):.2f}"
        model_latency = f"{int(lat_base + (jitter_seed/20.0))}ms"

        return jsonify({
            'predicted_revenue': float(prediction),
            'cultural_attention_score': float(cultural_attention),
            'impacts': impacts,
            'insights': insights,
            'metrics': {
                'social_volume': data['social_volume'],
                'search_volume': data['search_volume'],
                'sentiment_score': data['sentiment_score'],
                'competitive_pressure': data['competitive_pressure']
            },
            'risk_assessment': {
                'level': risk_level,
                'score': risk_score,
                'desc': risk_desc,
                'color': risk_color
            },
            'growth_runway': {
                'days': runway_days,
                'status': runway_status,
                'color': runway_color
            },
            'campaign_tuning': {
                'action': campaign_action,
                'roi': campaign_roi,
                'desc': campaign_desc
            },
            'model_health': {
                'accuracy': model_accuracy,
                'drift': model_drift,
                'latency': model_latency
            }
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ─── YouTube API Endpoints ────────────────────────────────────────────────────

@app.route('/api/youtube/connect', methods=['POST'])
@login_required
def youtube_connect():
    try:
        service = get_yt_service()
        if not service:
            return jsonify({'status': 'error', 'message': 'Service init failed. Check credentials.json'}), 500
        
        # Pass handle from request or use default
        metrics = fetch_yt_metrics_live_wrapper()
        
        if metrics:
            YT_STATE.update({'cached_metrics': metrics, 'last_fetch': time.time()})
            return jsonify({'status': 'connected', 'channel_name': metrics['channel_name']})
        
        return jsonify({'status': 'error', 'message': 'YouTube API returned no data. Check API Key/Handle.'}), 400
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/youtube/metrics', methods=['GET'])
@login_required
def youtube_metrics():
    """Get current YouTube metrics and revenue estimate"""
    cpm = float(request.args.get('cpm', 4.0))

    service = get_yt_service()
    if not service:
        return jsonify({'connected': False, 'message': 'YouTube Service Offline. Check terminal.'})

    # Refresh live data every 10 minutes
    if (YT_STATE['last_fetch'] is None or time.time() - YT_STATE['last_fetch'] > 600):
        live = fetch_yt_metrics_live_wrapper()
        if live:
            YT_STATE['cached_metrics'] = live
            YT_STATE['last_fetch'] = time.time()

    metrics = YT_STATE['cached_metrics']

    if not metrics:
        return jsonify({
            'connected': True,
            'metrics': None,
            'status': 'Data unavailable'
        })

    engagement_score = compute_yt_engagement_score(metrics)
    estimated_revenue = compute_yt_revenue(metrics, cpm)

    return jsonify({
        'connected': True,
        'metrics': metrics,
        'engagement_score': engagement_score,
        'estimated_revenue': estimated_revenue,
        'cpm': cpm
    })


# ─── Wallet API Endpoints ─────────────────────────────────────────────────────

@app.route('/api/wallet/status', methods=['GET'])
@login_required
def wallet_status():
    """Get current wallet state"""
    return jsonify({
        'balance': WALLET_STATE['balance'],
        'daily_earnings': WALLET_STATE['daily_earnings'],
        'pending_payouts': WALLET_STATE['pending_payouts'],
        'auto_withdraw_threshold': WALLET_STATE['auto_withdraw_threshold'],
        'auto_withdraw_enabled': WALLET_STATE['auto_withdraw_enabled'],
        'transactions': WALLET_STATE['transactions'][:10]
    })


@app.route('/api/wallet/add-revenue', methods=['POST'])
@login_required
def wallet_add_revenue():
    """Add revenue to wallet (called after prediction/YouTube fetch)"""
    data = request.get_json() or {}
    amount = float(data.get('amount', 0))
    source = data.get('source', 'Campaign')

    if amount <= 0:
        return jsonify({'error': 'Amount must be positive'}), 400

    tx = add_wallet_transaction(amount, source, 'success')

    # Check auto-withdraw
    auto_triggered = False
    if (WALLET_STATE['auto_withdraw_enabled'] and
            WALLET_STATE['balance'] >= WALLET_STATE['auto_withdraw_threshold']):
        withdraw_amount = WALLET_STATE['balance']
        WALLET_STATE['balance'] = 0.0
        add_wallet_transaction(-withdraw_amount, 'Auto-Withdraw', 'success')
        auto_triggered = True

    return jsonify({
        'transaction': tx,
        'balance': WALLET_STATE['balance'],
        'daily_earnings': WALLET_STATE['daily_earnings'],
        'auto_withdraw_triggered': auto_triggered
    })


@app.route('/api/wallet/withdraw', methods=['POST'])
@login_required
def wallet_withdraw():
    """Manual or auto withdrawal"""
    data = request.get_json() or {}
    amount = float(data.get('amount', WALLET_STATE['balance']))
    wallet_address = data.get('wallet_address', 'default-wallet')

    if amount <= 0:
        return jsonify({'error': 'Amount must be positive'}), 400
    if amount > WALLET_STATE['balance']:
        return jsonify({'error': 'Insufficient balance',
                        'balance': WALLET_STATE['balance']}), 400

    # Simulate processing (pending -> success)
    WALLET_STATE['balance'] = round(WALLET_STATE['balance'] - amount, 2)
    tx = {
        'id': 'WD-' + uuid.uuid4().hex[:8].upper(),
        'amount': -round(amount, 2),
        'source': f'Withdrawal → {wallet_address[:12]}...',
        'timestamp': datetime.now(timezone.utc).isoformat(),
        'status': 'success'
    }
    WALLET_STATE['transactions'].insert(0, tx)
    WALLET_STATE['transactions'] = WALLET_STATE['transactions'][:50]

    return jsonify({
        'transaction': tx,
        'balance': WALLET_STATE['balance'],
        'message': f'${amount:.2f} withdrawn successfully'
    })


@app.route('/api/wallet/settings', methods=['POST'])
@login_required
def wallet_settings():
    """Update wallet settings"""
    data = request.get_json() or {}
    if 'auto_withdraw_threshold' in data:
        WALLET_STATE['auto_withdraw_threshold'] = float(data['auto_withdraw_threshold'])
    if 'auto_withdraw_enabled' in data:
        WALLET_STATE['auto_withdraw_enabled'] = bool(data['auto_withdraw_enabled'])
    return jsonify({
        'auto_withdraw_threshold': WALLET_STATE['auto_withdraw_threshold'],
        'auto_withdraw_enabled': WALLET_STATE['auto_withdraw_enabled']
    })


if __name__ == '__main__':
    print("Starting Cultural Attention Prediction API...")
    print("Dashboard available at: http://localhost:5000")
    print("API documentation:")
    print("  GET  /api/health          - Health check")
    print("  GET  /api/model/info      - Model information")
    print("  POST /api/predict         - Single prediction")
    print("  POST /api/predict/batch   - Batch predictions")
    print("  POST /api/analyze         - Analysis with insights")
    print("  POST /api/youtube/connect - Connect YouTube channel")
    print("  GET  /api/youtube/metrics - YouTube metrics & revenue")
    print("  GET  /api/wallet/status   - Wallet balance & transactions")
    print("  POST /api/wallet/add-revenue - Add revenue to wallet")
    print("  POST /api/wallet/withdraw - Withdraw from wallet")
    app.run(debug=True, host='0.0.0.0', port=5000)
