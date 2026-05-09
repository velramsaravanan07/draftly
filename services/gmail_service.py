# import base64
# from auth.gmail_oauth import get_gmail_service

# def get_unread_emails():
#     service = get_gmail_service()
    
#     results = service.users().messages().list(
#         userId='me',
#         labelIds=['INBOX'],
#         q='is:unread'
#     ).execute()
    
#     messages = results.get('messages', [])
#     emails = []
    
#     for msg in messages[:50]:
#         detail = service.users().messages().get(
#             userId='me',
#             id=msg['id'],
#             format='full'
#         ).execute()
        
#         headers = detail['payload']['headers']
#         subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
#         sender  = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
#         msg_id  = next((h['value'] for h in headers if h['name'] == 'Message-ID'), '')
        
#         body = ""
#         if 'parts' in detail['payload']:
#             for part in detail['payload']['parts']:
#                 if part['mimeType'] == 'text/plain':
#                     data = part['body'].get('data', '')
#                     body = base64.urlsafe_b64decode(data).decode('utf-8')
#                     break
#         elif 'body' in detail['payload']:
#             data = detail['payload']['body'].get('data', '')
#             if data:
#                 body = base64.urlsafe_b64decode(data).decode('utf-8')
        
#         emails.append({
#             "id": msg['id'],
#             "message_id": msg_id,
#             "subject": subject,
#             "sender": sender,
#             "body": body[:500]
#         })
    
#     return emails

import base64
from auth.gmail_oauth import get_gmail_service
from datetime import datetime, timedelta
import time

def get_unread_emails():
    service = get_gmail_service()
    
    # Get emails from last 5 minutes only
    five_mins_ago = int((datetime.utcnow() - timedelta(minutes=5)).timestamp())
    
    results = service.users().messages().list(
        userId='me',
        labelIds=['INBOX'],
        q=f'is:unread after:{five_mins_ago}'
    ).execute()
    
    messages = results.get('messages', [])
    emails = []
    
    for msg in messages:
        detail = service.users().messages().get(
            userId='me',
            id=msg['id'],
            format='full'
        ).execute()
        
        headers = detail['payload']['headers']
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
        sender  = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
        msg_id  = next((h['value'] for h in headers if h['name'] == 'Message-ID'), '')
        
        # Get email timestamp
        msg_timestamp = int(detail.get('internalDate', 0)) / 1000
        msg_time = datetime.utcfromtimestamp(msg_timestamp)
        
        # Double check — only last 5 minutes
        if datetime.utcnow() - msg_time > timedelta(minutes=5):
            continue
        
        body = ""
        if 'parts' in detail['payload']:
            for part in detail['payload']['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body'].get('data', '')
                    body = base64.urlsafe_b64decode(data).decode('utf-8')
                    break
        elif 'body' in detail['payload']:
            data = detail['payload']['body'].get('data', '')
            if data:
                body = base64.urlsafe_b64decode(data).decode('utf-8')
        
        emails.append({
            "id": msg['id'],
            "message_id": msg_id,
            "subject": subject,
            "sender": sender,
            "body": body[:500],
            "received_at": msg_time.strftime("%Y-%m-%d %H:%M:%S")
        })
    
    return emails