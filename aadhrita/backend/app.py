from flask import Flask, request, jsonify
from dotenv import load_dotenv
import os
from functools import wraps
from flask_cors import CORS

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Enable CORS for all routes
CORS(app, resources={r"/*": {"origins": "*"}})

# Global dictionary to store OAuth state → {uid, code_verifier} mappings
oauth_state_map = {}

# Import services and models
from services import init_firebase, get_mongo_client
from models import User, Email, ExtractedData, users_collection, emails_collection, extracted_data_collection
from gmail_service import (
    list_messages_from_inbox, 
    get_message_full, parse_message, extract_codes_from_text,
    process_email_batch, structure_email_data, extract_keywords_from_text
)
import firebase_admin
from firebase_admin import auth as firebase_auth


# Middleware to verify token (simple uid token from login)
def verify_firebase_token(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Allow CORS preflight requests without requiring authentication
        if request.method == 'OPTIONS':
            return f(*args, **kwargs)

        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': 'No token provided'}), 401
        
        try:
            # Check if user exists with this uid/token
            user = User.find_by_uid(token)
            if not user:
                return jsonify({'error': 'User not found'}), 401
            
            request.uid = token
            request.user = user
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({'error': str(e)}), 401
    
    return decorated_function


# ============= AUTHENTICATION ROUTES =============

@app.route('/signup', methods=['POST'])
def signup():
    """Create a new user account with password hashing."""
    data = request.json or {}
    email = data.get('email', '').strip().lower()
    password = data.get('password', '').strip()
    
    if not email or not password:
        return jsonify({'error': 'email and password required'}), 400
    
    if len(password) < 6:
        return jsonify({'error': 'password must be at least 6 characters'}), 400
    
    try:
        # Check if user already exists
        existing_user = User.find_by_email(email)
        if existing_user:
            return jsonify({'error': 'Email already registered'}), 409
        
        # Create user in MongoDB with hashed password
        uid = User.create(email=email, password=password)
        
        return jsonify({
            'uid': uid,
            'email': email,
            'message': 'User created successfully'
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/login', methods=['POST'])
def login():
    """Login with email and password verification."""
    data = request.json or {}
    email = data.get('email', '').strip().lower()
    password = data.get('password', '').strip()
    
    if not email or not password:
        return jsonify({'error': 'email and password required'}), 400
    
    try:
        user = User.find_by_email(email)
        if not user:
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Verify password
        if not User.verify_password(password, user['password']):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        return jsonify({
            'uid': user['uid'],
            'email': user['email'],
            'message': 'Login successful'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============= USER ROUTES =============

@app.route('/user/profile', methods=['GET'])
@verify_firebase_token
def get_user_profile():
    """Get user profile."""
    try:
        user = User.find_by_uid(request.uid)
        if user:
            return jsonify({
                'uid': user['uid'],
                'email': user['email'],
                'created_at': str(user.get('created_at'))
            }), 200
        else:
            return jsonify({'error': 'User not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============= GMAIL OAUTH ROUTES =============

@app.route('/gmail/auth', methods=['GET'])
@verify_firebase_token
def gmail_auth():
    """Get Gmail OAuth authorization URL."""
    try:
        from gmail_service import get_gmail_oauth_url, generate_pkce_verifier
        
        # Generate PKCE code verifier and challenge
        code_verifier = generate_pkce_verifier()
        
        auth_url, state = get_gmail_oauth_url(code_verifier)
        
        # Store state → {uid, code_verifier} mapping for callback
        oauth_state_map[state] = {
            'uid': request.uid,
            'code_verifier': code_verifier
        }
        
        return jsonify({
            'auth_url': auth_url,
            'state': state
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/gmail/oauth-callback', methods=['GET'])
def gmail_oauth_callback():
    """Handle OAuth callback from Google."""
    try:
        from gmail_service import exchange_code_for_token
        
        code = request.args.get('code')
        state = request.args.get('state')
        
        if not code or not state:
            return '<h1>❌ Missing code or state parameter</h1>', 400
        
        # Look up uid and code_verifier from state
        if state not in oauth_state_map:
            return '<h1>❌ Invalid or expired state. Please try again.</h1>', 400
        
        state_data = oauth_state_map.pop(state)  # Remove used state
        uid = state_data['uid']
        code_verifier = state_data['code_verifier']
        
        # Exchange code for token using the code verifier
        token_dict = exchange_code_for_token(code, code_verifier)
        
        # Save token to user
        User.save_gmail_token(uid, token_dict)
        
        # Return success page that closes the popup
        return '''
        <html>
            <head>
                <style>
                    body {
                        font-family: Arial, sans-serif;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        height: 100vh;
                        margin: 0;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    }
                    .container {
                        text-align: center;
                        background: white;
                        padding: 40px;
                        border-radius: 10px;
                        box-shadow: 0 10px 25px rgba(0,0,0,0.2);
                    }
                    h1 {
                        color: #2ecc71;
                        margin: 0;
                    }
                    p {
                        color: #555;
                        margin-top: 10px;
                    }
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>✅ Gmail Connected!</h1>
                    <p>Authorization successful. Closing...</p>
                </div>
                <script>
                    // Notify opener window that auth succeeded
                    try {
                        if (window.opener && !window.opener.closed) {
                            window.opener.postMessage({ type: 'gmail-auth-success' }, '*');
                        }
                    } catch (e) {
                        // ignore
                    }

                    setTimeout(() => {
                        window.close();
                    }, 1500);
                </script>
            </body>
        </html>
        ''', 200
    except Exception as e:
        return f'<h1>❌ Error: {str(e)}</h1>', 500


@app.route('/gmail/connected', methods=['GET'])
@verify_firebase_token
def gmail_connected():
    """Check if user has Gmail connected."""
    try:
        is_connected = User.gmail_connected(request.uid)
        return jsonify({
            'connected': is_connected
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============= GMAIL EMAIL SYNC ROUTES =============

@app.route('/gmail/sync', methods=['POST'])
@verify_firebase_token
def sync_gmail():
    """Sync emails from Gmail inbox and extract structured data."""
    data = request.json or {}
    max_results = data.get('max_results', 20)
    
    try:
        from gmail_service import get_gmail_service_oauth, list_messages_from_inbox, process_email_batch
        
        # Get user's Gmail token
        gmail_token = User.get_gmail_token(request.uid)
        if not gmail_token:
            return jsonify({'error': 'Gmail not connected. Please authorize first.', 'need_auth': True}), 401
        
        # Get Gmail service with user's OAuth token
        service = get_gmail_service_oauth(gmail_token)
        
        # Get message list
        messages = list_messages_from_inbox(service, max_results=max_results)
        
        if not messages:
            return jsonify({'message': 'No emails found', 'processed': []}), 200
        
        # Process emails with keyword extraction
        processed = process_email_batch(service, messages, request.uid)
        
        return jsonify({
            'message': 'Emails synced successfully',
            'count': len(processed),
            'processed': processed
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/gmail/fetch-emails', methods=['POST'])
@verify_firebase_token
def fetch_emails():
    """(Legacy) Fetch emails from Gmail inbox and store in MongoDB."""
    return sync_gmail()


@app.route('/gmail/emails', methods=['GET'])
@verify_firebase_token
def list_emails():
    """Get stored emails from MongoDB, optionally filtered by category."""
    try:
        limit = request.args.get('limit', 50, type=int)
        category = request.args.get('category', None)
        
        if category:
            emails = Email.find_by_category(request.uid, category, limit=limit)
        else:
            emails = Email.find_by_uid(request.uid, limit=limit)
        
        return jsonify({
            'count': len(emails),
            'emails': [
                {
                    'id': str(e['_id']),
                    'subject': e['subject'],
                    'sender': e['sender'],
                    'snippet': e.get('snippet', ''),
                    'category': e.get('category'),
                    'deadlines': e.get('deadlines', []),
                    'created_at': str(e['created_at'])
                }
                for e in emails
            ]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/gmail/email/<email_id>', methods=['GET'])
@verify_firebase_token
def get_email_detail(email_id):
    """Get full email details with extracted data."""
    try:
        from bson import ObjectId
        
        email = Email.find_by_message_id(request.uid, email_id)
        if not email:
            # Try by ObjectId
            try:
                email = emails_collection.find_one({'_id': ObjectId(email_id), 'uid': request.uid})
            except:
                return jsonify({'error': 'Email not found'}), 404
        
        if not email:
            return jsonify({'error': 'Email not found'}), 404
        
        extracted = ExtractedData.find_by_email_id(email['_id'])
        
        return jsonify({
            'id': str(email['_id']),
            'subject': email['subject'],
            'sender': email['sender'],
            'body': email['body'],
            'category': email.get('category'),
            'deadlines': email.get('deadlines', []),
            'keywords_found': email.get('keywords_found', {}),
            'extracted_data': [
                {
                    'type': e['data_type'],
                    'content': e['extracted_content']
                }
                for e in extracted
            ],
            'created_at': str(email['created_at'])
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/gmail/categories', methods=['GET'])
@verify_firebase_token
def get_categories_stats():
    """Get dashboard statistics - count by category."""
    try:
        stats = Email.get_categories_count(request.uid)
        
        # Format for chart display
        categories_data = {
            'categories': [s['_id'] for s in stats],
            'counts': [s['count'] for s in stats],
            'total': sum(s['count'] for s in stats)
        }
        
        return jsonify(categories_data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/gmail/dashboard', methods=['GET'])
@verify_firebase_token
def get_dashboard():
    """Get complete dashboard data."""
    try:
        # Get category statistics
        stats = Email.get_categories_count(request.uid)
        
        # Get recent emails with deadlines
        recent_emails = Email.find_by_uid(request.uid, limit=10)
        emails_with_deadlines = [
            {
                'id': str(e['_id']),
                'subject': e['subject'],
                'category': e.get('category'),
                'deadlines': e.get('deadlines', []),
                'created_at': str(e['created_at'])
            }
            for e in recent_emails
            if e.get('deadlines')
        ]
        
        # Count total emails for user
        total_emails = len(list(emails_collection.find({'uid': request.uid})))
        
        return jsonify({
            'statistics': {
                'categories': [s['_id'] for s in stats],
                'counts': [s['count'] for s in stats],
                'total': sum(s['count'] for s in stats)
            },
            'upcoming_deadlines': emails_with_deadlines,
            'total_emails': total_emails
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============= DATA EXTRACTION ROUTES =============

@app.route('/extract/codes', methods=['POST'])
@verify_firebase_token
def extract_codes():
    """Extract codes/OTPs from text."""
    data = request.json or {}
    text = data.get('text', '')
    
    if not text:
        return jsonify({'error': 'text required'}), 400
    
    try:
        extracted = extract_codes_from_text(text)
        return jsonify({'extracted': extracted}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/extracted-data', methods=['GET'])
@verify_firebase_token
def get_extracted_data():
    """Get all extracted data for user."""
    try:
        data_type = request.args.get('type', None)
        data = ExtractedData.find_by_uid(request.uid, data_type=data_type)
        
        return jsonify({
            'count': len(data),
            'data': [
                {
                    'id': str(d['_id']),
                    'type': d['data_type'],
                    'content': d['extracted_content'],
                    'created_at': str(d['created_at'])
                }
                for d in data
            ]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============= CHATBOT ROUTES =============

@app.route('/chatbot', methods=['POST'])
@verify_firebase_token
def chatbot():
    """Chatbot that answers questions about internships, jobs, workshops, webinars, and events."""
    try:
        data = request.json or {}
        question = data.get('question', '').strip().lower()

        print(f"DEBUG: Chatbot called with UID: {request.uid}, question: {question}")

        if not question:
            return jsonify({'response': 'Please ask me a question about internships, jobs, workshops, webinars, or events.'}), 200

        # Define keywords for each category
        category_keywords = {
            'internship': ['internship', 'intern', 'internships', 'internship opportunities'],
            'job': ['job', 'jobs', 'position', 'positions', 'hiring', 'recruitment', 'career', 'careers'],
            'workshop': ['workshop', 'workshops', 'training', 'course', 'courses', 'bootcamp'],
            'webinar': ['webinar', 'webinars', 'seminar', 'seminars', 'online event', 'virtual event'],
            'event': ['event', 'events', 'conference', 'conferences', 'meetup', 'meetups', 'summit', 'networking']
        }

        # Check for specific questions
        if any(word in question for word in ['how many', 'count', 'total', 'number of']):
            # Handle count questions with generic responses
            if 'internship' in question:
                return jsonify({'response': 'I can help you find internship opportunities. Check your email or visit our internship portal for current openings.'}), 200
            elif 'job' in question:
                return jsonify({'response': 'I can help you find job opportunities. Check your email or visit our job portal for current positions.'}), 200
            elif 'workshop' in question:
                return jsonify({'response': 'I can help you find workshop opportunities. Check your email or visit our workshop portal for upcoming sessions.'}), 200
            elif 'webinar' in question:
                return jsonify({'response': 'I can help you find webinar opportunities. Check your email or visit our webinar portal for upcoming sessions.'}), 200
            elif 'event' in question:
                return jsonify({'response': 'I can help you find event opportunities. Check your email or visit our events portal for upcoming gatherings.'}), 200
            else:
                return jsonify({'response': 'I can help you find information about internships, jobs, workshops, webinars, and events. What specific category are you interested in?'}), 200

        # Check if question is about any category
        matched_category = None
        for category, keywords in category_keywords.items():
            if any(keyword in question for keyword in keywords):
                matched_category = category
                break

        if not matched_category:
            return jsonify({
                'response': 'I can help you with information about internships, jobs, workshops, webinars, or events. What would you like to know?'
            }), 200

        # Provide generic helpful responses based on category
        responses = {
            'internship': 'Internships are a great way to gain experience! I can help you find internship opportunities. Check your email for recent internship postings, or visit our internship portal for current openings.',
            'job': 'Looking for job opportunities? I can help you find positions that match your skills. Check your email for recent job postings, or visit our job portal for current openings.',
            'workshop': 'Workshops are excellent for skill development! I can help you find workshop opportunities. Check your email for upcoming workshops, or visit our workshop portal for current sessions.',
            'webinar': 'Webinars are convenient for learning! I can help you find webinar opportunities. Check your email for upcoming webinars, or visit our webinar portal for current sessions.',
            'event': 'Events are great for networking! I can help you find event opportunities. Check your email for upcoming events, or visit our events portal for current gatherings.'
        }

        return jsonify({
            'response': responses.get(matched_category, 'I can help you find information about that topic. What specific questions do you have?'),
            'category': matched_category
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/debug/user', methods=['GET'])
@verify_firebase_token
def debug_user():
    """Debug endpoint to check current user and their email count."""
    try:
        # Get email counts
        stats = Email.get_categories_count(request.uid)
        total_emails = sum(s['count'] for s in stats)
        
        # Get user info
        user = User.find_by_uid(request.uid)
        
        return jsonify({
            'uid': request.uid,
            'user_email': user['email'] if user else 'unknown',
            'total_emails': total_emails,
            'categories': stats
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    try:
        # Check MongoDB connection (removed Firebase check since we're using bcrypt auth)
        client = get_mongo_client()
        client.admin.command('ping')
        return jsonify({'status': 'healthy'}), 200
    except Exception as e:
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)
