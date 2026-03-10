import os
import pickle
import time
from datetime import datetime, timedelta
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request

# Scopes required for YouTube Data and Analytics
SCOPES = [
    'https://www.googleapis.com/auth/youtube.readonly',
    'https://www.googleapis.com/auth/yt-analytics.readonly',
    'https://www.googleapis.com/auth/gmail.send' # Keep existing Gmail scope
]

CACHE_FILE = 'youtube_cache.json'
TOKEN_FILE = 'token.pickle'
CREDENTIALS_FILE = 'credentials.json'

class YouTubeService:
    def __init__(self, api_key=None):
        self.api_key = api_key
        self.creds = None
        if not self.api_key:
            self.creds = self._authenticate()
            self.youtube_data = build('youtube', 'v3', credentials=self.creds)
            self.youtube_analytics = build('youtubeAnalytics', 'v2', credentials=self.creds)
        else:
            self.youtube_data = build('youtube', 'v3', developerKey=self.api_key)
            self.youtube_analytics = None # Analytics API requires OAuth
            
        self.cache = {}
        self.cache_duration = 600  # 10 minutes cache

    def _authenticate(self):
        # ... (stays the same as before) ...
        creds = None
        if os.path.exists(TOKEN_FILE):
            with open(TOKEN_FILE, 'rb') as token:
                creds = pickle.load(token)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(CREDENTIALS_FILE):
                    return None
                flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
                creds = flow.run_local_server(port=0)
            
            with open(TOKEN_FILE, 'wb') as token:
                pickle.dump(creds, token)
        return creds

    def get_channel_id(self, handle):
        """Resolves handle (e.g. @sriganthlegend) to channel ID."""
        clean_handle = handle.lstrip('@')
        # forHandle works with both developerKey and Credentials
        response = self.youtube_data.channels().list(
            part='id',
            forHandle=clean_handle
        ).execute()
        
        items = response.get('items', [])
        if not items:
            search_response = self.youtube_data.search().list(
                part='snippet',
                q=handle,
                type='channel',
                maxResults=1
            ).execute()
            search_items = search_response.get('items', [])
            if search_items:
                return search_items[0]['snippet']['channelId']
            return None
        return items[0]['id']

    def fetch_live_metrics(self, handle="@sriganthlegend438"):
        """Fetches all metrics. Uses Analytics if OAuth is active, else uses estimates."""
        try:
            if handle in self.cache:
                data, timestamp = self.cache[handle]
                if time.time() - timestamp < self.cache_duration:
                    return data

            channel_id = self.get_channel_id(handle)
            if not channel_id: return None

            ch_response = self.youtube_data.channels().list(
                part='statistics,snippet',
                id=channel_id
            ).execute()
            
            ch_item = ch_response['items'][0]
            stats = ch_item['statistics']
            snippet = ch_item['snippet']

            total_views = int(stats.get('viewCount', 0))
            
            # Default values for private analytics
            views_24h = 0
            watch_time_min = 0
            likes_24h = 0
            comments_24h = 0
            avg_duration = 0

            # 4. Try Private Analytics (OAuth Only)
            if self.youtube_analytics:
                try:
                    end_date = datetime.now().strftime('%Y-%m-%d')
                    start_date = (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d')
                    
                    analytics_response = self.youtube_analytics.reports().query(
                        ids=f'channel=={channel_id}',
                        startDate=start_date, endDate=end_date,
                        metrics='views,estimatedMinutesWatched,averageViewDuration,likes,comments',
                        dimensions='day'
                    ).execute()

                    rows = analytics_response.get('rows', [])
                    if rows:
                        latest_row = rows[-1]
                        views_24h, watch_time_min, avg_duration, likes_24h, comments_24h = latest_row[1:6]
                except Exception:
                    pass # Fallback to approximation if analytics fails

            # 5. Approximation Logic (if Analytics not available)
            if views_24h == 0:
                # Approximate 24h views as 0.2% of total views (conservative estimate)
                views_24h = int(total_views * 0.002)
                watch_time_min = views_24h * 4.5 # ~4.5 mins avg
                likes_24h = int(views_24h * 0.04) # 4% like rate
                avg_duration = 270 # 4.5 mins

            result = {
                "channel_name": snippet.get('title', 'Sriganth Legend'),
                "handle": "@sriganthlegend438",
                "channel_url": "https://www.youtube.com/@sriganthlegend438",
                "subscribers": int(stats.get('subscriberCount', 0)),
                "total_views": total_views,
                "views_24h": int(views_24h),
                "watch_time_hours": round(watch_time_min / 60, 1),
                "likes_24h": int(likes_24h),
                "comments_24h": int(comments_24h),
                "avg_view_duration_sec": int(avg_duration),
                "videos_count": int(stats.get('videoCount', 0))
            }

            self.cache[handle] = (result, time.time())
            return result
        except Exception as e:
            print(f"YouTube Service Error: {e}")
            return None

if __name__ == "__main__":
    # Test with API key from env; falls back to OAuth via credentials.json
    api_key = os.environ.get('YOUTUBE_API_KEY')
    service = YouTubeService(api_key=api_key)
    result = service.fetch_live_metrics("@sriganthlegend438")
    import json as _json
    print(_json.dumps(result, indent=2))
