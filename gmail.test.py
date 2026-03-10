import base64
import os
import pickle
from email.message import EmailMessage
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# If modifying these SCOPES, delete the file token.pickle.
SCOPES = ['https://www.googleapis.com/auth/gmail.send']

def authenticate_gmail():
    """Authenticates the user and returns the Gmail service."""
    creds = None
    # The file token.pickle stores the user's access and refresh tokens.
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
            
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if not os.path.exists('credentials.json'):
            print("Error: 'credentials.json' not found. Please place your Google Cloud OAuth credentials file in the root directory.")
            return None
            
        flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
        creds = flow.run_local_server(port=0)
        
        # Save the credentials for the next run
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)

    return build('gmail', 'v1', credentials=creds)

def send_test_notification(service, recipient_email):
    """Sends a test email via Gmail API."""
    try:
        message = EmailMessage()
        message.set_content(f"Hello,\n\nThis is a real-time notification test from the FORUM Revenue Forecast Engine for {recipient_email}.\n\nGlobal Intelligence System: ACTIVE\nYouTube Sync: OK\n\nTimestamp: {os.uname().nodename if hasattr(os, 'uname') else 'SYSTEM-01'}")
        
        message['To'] = recipient_email
        message['From'] = 'me'
        message['Subject'] = "🚀 FORUM Engine: Email Integration Test"

        # encoded message
        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()

        create_message = {
            'raw': encoded_message
        }
        
        send_message = service.users().messages().send(userId="me", body=create_message).execute()
        print(f"✅ Success: Email sent to {recipient_email} (ID: {send_message['id']})")
        return True
    except Exception as e:
        print(f"❌ Error sending to {recipient_email}: {e}")
        return False

if __name__ == "__main__":
    print("--- Gmail API Connectivity Test ---")
    service = authenticate_gmail()
    
    if service:
        recipients = ["sriganthlegend@gmail.com", "sriganthm2006@gmail.com"]
        for email in recipients:
            send_test_notification(service, email)
    else:
        print("Setup incomplete. Please ensure credentials.json is present.")
