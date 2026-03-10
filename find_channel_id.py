from googleapiclient.discovery import build
import sys

api_key = "AIzaSyBQxXEF0_Ax6GykPtLtzn87X9tD5wqf9wQ"
handle = "@sriganthlegend"

try:
    youtube = build('youtube', 'v3', developerKey=api_key)
    
    # Try search
    search_response = youtube.search().list(
        q=handle,
        type='channel',
        part='id,snippet',
        maxResults=1
    ).execute()
    
    if search_response.get('items'):
        item = search_response['items'][0]
        channel_id = item['id']['channelId']
        title = item['snippet']['title']
        print(f"FOUND: {title} ({channel_id})")
    else:
        print("NOT FOUND via search")
        
except Exception as e:
    print(f"ERROR: {e}")
