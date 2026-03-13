import base64
import os
import re
import json
import secrets
import hashlib
from datetime import datetime, timedelta
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google.oauth2 import service_account
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from email.mime.text import MIMEText

# Keywords to search for in emails
KEYWORDS = {
    'internship': ['internship', 'intern'],
    'job': ['job', 'position', 'hiring', 'recruitment', 'apply now'],
    'workshop': ['workshop', 'training', 'course'],
    'webinar': ['webinar', 'seminar', 'online event'],
    'event': ['event', 'conference', 'meetup', 'summit']
}

# Patterns to extract deadlines
DEADLINE_PATTERNS = [
    r'deadline[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
    r'deadline[:\s]+(\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{2,4})',
    r'deadline[:\s]+(\d{4}-\d{2}-\d{2})',
    r'due[:\s]+(?:date[:\s]+)?(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
    r'due[:\s]+(?:date[:\s]+)?(\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{2,4})',
    r'due[:\s]+(?:date[:\s]+)?(\d{4}-\d{2}-\d{2})',
    r'by[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
    r'by[:\s]+(\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{2,4})',
    r'by[:\s]+(\d{4}-\d{2}-\d{2})',
    r'until[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
    r'until[:\s]+(\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{2,4})',
    r'until[:\s]+(\d{4}-\d{2}-\d{2})',
    r'closing[:\s]+(?:date[:\s]+)?(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
    r'closing[:\s]+(?:date[:\s]+)?(\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{2,4})',
    r'closing[:\s]+(?:date[:\s]+)?(\d{4}-\d{2}-\d{2})',
    r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',  # Date pattern
    r'(\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{2,4})',  # Month name dates
    r'(\d{4}-\d{2}-\d{2})',  # ISO date format
]

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def generate_pkce_verifier():
    """Generate a PKCE code verifier."""
    return secrets.token_urlsafe(32)

def generate_pkce_challenge(verifier):
    """Generate a PKCE code challenge from verifier."""
    digest = hashlib.sha256(verifier.encode('utf-8')).digest()
    return base64.urlsafe_b64encode(digest).decode('utf-8').rstrip('=')

def get_gmail_oauth_url(code_verifier, client_secret_file='./gmail_credentials.json'):
    """Generate OAuth2 authorization URL for Gmail with PKCE."""
    try:
        # Generate PKCE challenge from the provided verifier
        code_challenge = generate_pkce_challenge(code_verifier)

        flow = Flow.from_client_secrets_file(
            client_secret_file,
            scopes=SCOPES,
            redirect_uri='http://localhost:5000/gmail/oauth-callback'
        )

        # Add PKCE parameters
        flow.code_verifier = code_verifier

        auth_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            code_challenge=code_challenge,
            code_challenge_method='S256'
        )

        # Return both URL and state
        return auth_url, state
    except Exception as e:
        raise RuntimeError(f'Failed to generate OAuth URL: {str(e)}')

def get_gmail_service_oauth(gmail_token_dict):
    """Get Gmail service using OAuth2 token."""
    try:
        # Reconstruct credentials from stored token
        creds = Credentials.from_authorized_user_info(gmail_token_dict, SCOPES)
        
        # Refresh if needed
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
        
        service = build('gmail', 'v1', credentials=creds)
        return service
    except Exception as e:
        raise RuntimeError(f'Failed to initialize Gmail service: {str(e)}')

def exchange_code_for_token(code, code_verifier, client_secret_file='./gmail_credentials.json'):
    """Exchange authorization code for access token using PKCE."""
    try:
        flow = Flow.from_client_secrets_file(
            client_secret_file,
            scopes=SCOPES,
            redirect_uri='http://localhost:5000/gmail/oauth-callback'
        )

        # Set the code verifier for PKCE
        flow.code_verifier = code_verifier

        # Exchange code for token
        flow.fetch_token(code=code)
        creds = flow.credentials

        # Return token as dict for storage
        token_dict = {
            'token': creds.token,
            'refresh_token': creds.refresh_token,
            'token_uri': creds.token_uri,
            'client_id': creds.client_id,
            'client_secret': creds.client_secret,
            'scopes': SCOPES
        }
        return token_dict
    except Exception as e:
        raise RuntimeError(f'Failed to exchange code for token: {str(e)}')


def get_message_full(service, message_id):
    """Fetch full message details including body."""
    try:
        message = service.users().messages().get(
            userId='me',
            id=message_id,
            format='full'
        ).execute()
        return message
    except Exception as e:
        raise RuntimeError(f'Failed to fetch message: {str(e)}')


def parse_message(message):
    """Parse Gmail message and extract subject, sender, body."""
    try:
        headers = message['payload'].get('headers', [])
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
        sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
        
        body = extract_body_from_message(message)
        
        return {
            'message_id': message['id'],
            'subject': subject,
            'sender': sender,
            'body': body,
            'snippet': message.get('snippet', '')
        }
    except Exception as e:
        raise RuntimeError(f'Failed to parse message: {str(e)}')


def extract_body_from_message(message):
    """Extract plain text body from message."""
    try:
        if 'parts' in message['payload']:
            # Multi-part message
            parts = message['payload']['parts']
            text_part = next(
                (p for p in parts if p['mimeType'] == 'text/plain'),
                next((p for p in parts if p['mimeType'] == 'text/html'), None)
            )
            if text_part and 'data' in text_part.get('body', {}):
                data = text_part['body']['data']
                return base64.urlsafe_b64decode(data.replace('-', '+').replace('_', '/')).decode('utf-8', errors='ignore')
        else:
            # Simple message
            data = message['payload'].get('body', {}).get('data', '')
            if data:
                return base64.urlsafe_b64decode(data.replace('-', '+').replace('_', '/')).decode('utf-8', errors='ignore')
        return ''
    except Exception as e:
        return f'Error extracting body: {str(e)}'


def extract_codes_from_text(text):
    """Extract OTPs, codes, tokens from text using regex patterns."""
    patterns = {
        'otp': r'\b\d{4,6}\b',  # 4-6 digit codes
        'code': r'[A-Z0-9]{6,10}',  # alphanumeric codes
        'token': r'(?:token|code|key)[\s:=]+([A-Za-z0-9\-_.]+)',  # specific token patterns
        'link': r'https?://[^\s]+'  # URLs
    }
    
    extracted = {}
    for pattern_name, pattern in patterns.items():
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            extracted[pattern_name] = list(set(matches))[:5]  # Get unique, limit to 5
    
    return extracted


def extract_keywords_from_text(text, subject=''):
    """Extract keywords and deadlines from email text and subject."""
    combined_text = (subject + ' ' + text).lower()
    
    found_keywords = {}
    for keyword_type, keywords in KEYWORDS.items():
        for keyword in keywords:
            if keyword.lower() in combined_text:
                found_keywords[keyword_type] = keyword
                break
    
    # Extract deadline dates
    deadlines = []
    
    # First, try to find specific date patterns
    date_patterns = [
        r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',  # Date pattern like 15/03/2024
        r'(\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{2,4})',  # Month name dates like March 15, 2024
        r'(\d{4}-\d{2}-\d{2})',  # ISO date format like 2024-03-20
    ]
    
    for pattern in date_patterns:
        matches = re.findall(pattern, combined_text, re.IGNORECASE)
        if matches:
            deadlines.extend(matches)
    
    # Then try contextual patterns that should be followed by dates
    context_patterns = [
        r'deadline[:\s]+([a-z0-9\s/-]+)',
        r'due[:\s]+(?:date[:\s]+)?([a-z0-9\s/-]+)',
        r'by[:\s]+([a-z0-9\s/-]+)',
        r'until[:\s]+([a-z0-9\s/-]+)',
        r'closing[:\s]+(?:date[:\s]+)?([a-z0-9\s/-]+)',
        r'submit[:\s]+by[:\s]+([a-z0-9\s/-]+)',
        r'application[:\s]+deadline[:\s]+([a-z0-9\s/-]+)',
        r'registration[:\s]+deadline[:\s]+([a-z0-9\s/-]+)',
        r'apply[:\s]+by[:\s]+([a-z0-9\s/-]+)',
        r'last[:\s]+date[:\s]+([a-z0-9\s/-]+)',
    ]
    
    for pattern in context_patterns:
        matches = re.findall(pattern, combined_text, re.IGNORECASE)
        if matches:
            # Filter matches to only include those that look like dates
            for match in matches:
                cleaned = match.strip()
                # Check if it contains date-like patterns
                if (re.search(r'\d{1,2}[/-]\d{1,2}', cleaned) or 
                    re.search(r'\d{4}-\d{2}-\d{2}', cleaned) or
                    re.search(r'(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{1,2}', cleaned, re.IGNORECASE) or
                    re.search(r'\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)', cleaned, re.IGNORECASE)):
                    if len(cleaned) <= 20:  # Reasonable length limit
                        deadlines.append(cleaned)
    
    # Remove duplicates and clean up
    unique_deadlines = list(set(deadlines))
    # Sort by length (shorter, more specific dates first)
    unique_deadlines.sort(key=len)
    
    return {
        'category': found_keywords.keys() if found_keywords else [],
        'primary_category': list(found_keywords.keys())[0] if found_keywords else None,
        'deadlines': unique_deadlines[:3],  # Get unique, limit to 3
        'found_keywords': found_keywords
    }


def structure_email_data(parsed_message):
    """Structure email data with keyword extraction."""
    subject = parsed_message['subject']
    body = parsed_message['body']
    sender = parsed_message['sender']
    
    # Extract keywords and deadlines
    extracted = extract_keywords_from_text(body, subject)
    
    return {
        'message_id': parsed_message['message_id'],
        'subject': subject,
        'sender': sender,
        'body': body[:500],  # Store first 500 chars of body
        'snippet': parsed_message.get('snippet', ''),
        'category': extracted['primary_category'],
        'categories': list(extracted['category']),
        'deadlines': extracted['deadlines'],
        'keywords_found': extracted['found_keywords'],
        'extracted_codes': extract_codes_from_text(body)
    }


def list_messages_from_inbox(service, max_results=10):
    """Get list of messages from inbox."""
    try:
        results = service.users().messages().list(
            userId='me',
            q='in:inbox',
            maxResults=max_results
        ).execute()
        return results.get('messages', [])
    except Exception as e:
        raise RuntimeError(f'Failed to list messages: {str(e)}')


def process_email_batch(service, messages, uid):
    """Process a batch of messages with keyword extraction and store in database."""
    from models import Email, ExtractedData
    
    processed = []
    for msg in messages:
        try:
            full_message = get_message_full(service, msg['id'])
            parsed = parse_message(full_message)
            
            # Structure email data with keyword extraction
            structured = structure_email_data(parsed)
            
            # Store email in database with structured data
            email_id = Email.create(
                uid=uid,
                message_id=structured['message_id'],
                subject=structured['subject'],
                sender=structured['sender'],
                body=structured['body'],
                snippet=structured['snippet'],
                category=structured['category'],  # Extracted category
                deadlines=structured['deadlines'],  # Extracted deadlines
                keywords_found=structured['keywords_found']  # Found keywords
            )
            
            # Store extracted codes (OTPs, tokens, etc.)
            if structured['extracted_codes']:
                for code_type, codes in structured['extracted_codes'].items():
                    ExtractedData.create(
                        uid=uid,
                        email_id=email_id,
                        data_type=code_type,
                        extracted_content=codes,
                        source='gmail'
                    )
            
            processed.append({
                'email_id': str(email_id),
                'subject': structured['subject'],
                'sender': structured['sender'],
                'category': structured['category'],
                'deadlines': structured['deadlines'],
                'keywords_found': structured['keywords_found'],
                'extracted_codes': structured['extracted_codes']
            })
        except Exception as e:
            print(f'Error processing message {msg["id"]}: {str(e)}')
            continue
    
    return processed
