from pymongo import MongoClient
from datetime import datetime
import os
import uuid
import bcrypt

# Get MongoDB client
mongo_uri = os.getenv('MONGODB_URI')
if not mongo_uri:
    raise ValueError('MONGODB_URI environment variable is not set. Create a .env file with MONGODB_URI set.')

client = MongoClient(mongo_uri)

# Get database name from URI or use default
if '/' in mongo_uri.split('@')[-1]:
    # Database name is in the URI after the last /
    db_name = mongo_uri.split('/')[-1].split('?')[0]
    db = client[db_name]
else:
    # Fallback to default
    db = client['aadhrita']

# Collections
users_collection = db['users']
emails_collection = db['emails']
extracted_data_collection = db['extracted_data']

# Make them available for import
__all__ = ['users_collection', 'emails_collection', 'extracted_data_collection', 'User', 'Email', 'ExtractedData']


class User:
    @staticmethod
    def hash_password(password):
        """Hash a password using bcrypt."""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    @staticmethod
    def verify_password(password, hashed_password):
        """Verify a password against its hash."""
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
    
    @staticmethod
    def create(email, password):
        """Create a new user in MongoDB with hashed password."""
        uid = str(uuid.uuid4())
        hashed_password = User.hash_password(password)
        user = {
            'uid': uid,
            'email': email.lower().strip(),
            'password': hashed_password,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        result = users_collection.insert_one(user)
        return uid

    @staticmethod
    def find_by_uid(uid):
        """Find user by UID."""
        return users_collection.find_one({'uid': uid})

    @staticmethod
    def find_by_email(email):
        """Find user by email."""
        return users_collection.find_one({'email': email.lower().strip()})
    
    @staticmethod
    def save_gmail_token(uid, token_dict):
        """Save Gmail OAuth token for user."""
        users_collection.update_one(
            {'uid': uid},
            {
                '$set': {
                    'gmail_token': token_dict,
                    'gmail_connected': True,
                    'updated_at': datetime.utcnow()
                }
            }
        )
    
    @staticmethod
    def get_gmail_token(uid):
        """Get Gmail OAuth token for user."""
        user = users_collection.find_one({'uid': uid})
        if user and user.get('gmail_token'):
            return user['gmail_token']
        return None
    
    @staticmethod
    def gmail_connected(uid):
        """Check if user has Gmail connected."""
        user = users_collection.find_one({'uid': uid})
        return user and user.get('gmail_connected', False) if user else False


class Email:
    @staticmethod
    def create(uid, message_id, subject, sender, body, snippet=None, labels=None, 
               category=None, deadlines=None, keywords_found=None):
        """Create a new email record with optional structured data."""
        email = {
            'uid': uid,
            'message_id': message_id,
            'subject': subject,
            'sender': sender,
            'body': body,
            'snippet': snippet,
            'labels': labels or [],
            'category': category,  # internship, job, workshop, webinar, event
            'deadlines': deadlines or [],
            'keywords_found': keywords_found or {},
            'parsed_data': None,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        result = emails_collection.insert_one(email)
        return result.inserted_id

    @staticmethod
    def find_by_uid(uid, limit=50, category=None):
        """Find all emails for a user, optionally filtered by category."""
        query = {'uid': uid}
        if category:
            query['category'] = category
        return list(emails_collection.find(query).sort('created_at', -1).limit(limit))

    @staticmethod
    def find_by_category(uid, category, limit=50):
        """Find emails by category."""
        return list(emails_collection.find({'uid': uid, 'category': category}).sort('created_at', -1).limit(limit))

    @staticmethod
    def find_by_message_id(uid, message_id):
        """Find a specific email by message ID."""
        return emails_collection.find_one({'uid': uid, 'message_id': message_id})

    @staticmethod
    def get_categories_count(uid):
        """Get count of emails by category for a user."""
        return list(emails_collection.aggregate([
            {'$match': {'uid': uid, 'category': {'$ne': None}}},
            {'$group': {'_id': '$category', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}}
        ]))

    @staticmethod
    def get_by_deadline_range(uid, start_date=None, end_date=None):
        """Get emails with deadlines in a date range."""
        query = {'uid': uid, 'deadlines': {'$ne': []}}
        # This is a basic query - in production, would need proper date parsing
        return list(emails_collection.find(query).sort('created_at', -1))

    @staticmethod
    def update_parsed_data(email_id, parsed_data):
        """Update parsed data for an email."""
        emails_collection.update_one(
            {'_id': email_id},
            {'$set': {'parsed_data': parsed_data, 'updated_at': datetime.utcnow()}}
        )


class ExtractedData:
    @staticmethod
    def create(uid, email_id, data_type, extracted_content, source=None):
        """Create a new extracted data record."""
        extracted = {
            'uid': uid,
            'email_id': email_id,
            'data_type': data_type,  # e.g., 'otp', 'code', 'token', 'custom'
            'extracted_content': extracted_content,
            'source': source,
            'created_at': datetime.utcnow()
        }
        result = extracted_data_collection.insert_one(extracted)
        return result.inserted_id

    @staticmethod
    def find_by_uid(uid, data_type=None):
        """Find extracted data for a user."""
        query = {'uid': uid}
        if data_type:
            query['data_type'] = data_type
        return list(extracted_data_collection.find(query).sort('created_at', -1))

    @staticmethod
    def find_by_email_id(email_id):
        """Find all extracted data for an email."""
        return list(extracted_data_collection.find({'email_id': email_id}))
