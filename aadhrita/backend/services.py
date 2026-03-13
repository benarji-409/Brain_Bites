import os

# initialize Firebase Admin
import firebase_admin
from firebase_admin import credentials, auth as firebase_auth

# initialize MongoDB
from pymongo import MongoClient

# initialize Gmail API
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build


def init_firebase():
    if not firebase_admin._apps:
        cred_path = os.getenv('FIREBASE_SERVICE_ACCOUNT')
        if cred_path:
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
        else:
            raise RuntimeError('FIREBASE_SERVICE_ACCOUNT not set')


def get_mongo_client():
    uri = os.getenv('MONGODB_URI')
    if not uri:
        raise RuntimeError('MONGODB_URI not set')
    return MongoClient(uri)


def get_gmail_service():
    creds_json = os.getenv('GMAIL_CREDENTIALS_JSON')
    token_json = os.getenv('GMAIL_TOKEN_JSON')
    if not creds_json or not token_json:
        raise RuntimeError('Gmail credentials not configured')
    creds = Credentials.from_authorized_user_file(token_json, scopes=['https://www.googleapis.com/auth/gmail.readonly'])
    service = build('gmail', 'v1', credentials=creds)
    return service
