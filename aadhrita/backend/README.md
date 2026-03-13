# Remaindz - Full Stack Application Setup Guide

## Overview
Remaindz is a comprehensive email management and reminder application that integrates:
- **Frontend**: HTML/CSS/JS (Tailwind CSS)
- **Backend**: Python Flask API
- **Authentication**: Firebase
- **Database**: MongoDB
- **Email Integration**: Gmail API
- **AI/ML**: External Model API

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- MongoDB (local or Atlas)
- Firebase project with service account
- Gmail API credentials
- Node.js (optional, for npm packages)

### 1. Install Python Dependencies

```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```env
MONGODB_URI=mongodb://localhost:27017/remaindz
FIREBASE_CREDENTIALS_JSON={"type": "service_account", "project_id": "...", ...}
MODEL_API_KEY=your_api_key_here
```

### 3. Obtain Firebase Service Account

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Select your project → Settings → Service Accounts
3. Download the JSON key file
4. Add the entire JSON to `FIREBASE_CREDENTIALS_JSON` in `.env` (keep it as a string)

### 4. Set Up Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable the Gmail API
3. Create OAuth 2.0 credentials (Desktop App)
4. Download the credentials and save as `credentials.json` in the backend folder
5. Run this script once to generate `token.json`:

```python
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
creds = flow.run_local_server(port=0)

with open('token.json', 'w') as token:
    token.write(creds.to_json())
```

### 5. Run the Backend Server

```powershell
python app.py
# Server runs on http://localhost:5000
```

### 6. Verify Setup

Visit `http://localhost:5000/health` - should return `{"status": "healthy"}`

---

## 📁 Project Structure

```
d:\aadhrita\
├── frontend/
│   ├── index.html       # Landing page
│   ├── login.html       # Login page (with JS integration)
│   ├── signup.html      # Signup page (with JS integration)
│   ├── home.html        # Dashboard (with API integration)
│   ├── messages.html    # Gmail messages (with API integration)
│   ├── chatbot.html     # Chatbot interface
│   ├── calendar.html    # Calendar view
│   └── settings.html    # User settings
│
└── backend/
    ├── app.py           # Main Flask application
    ├── models.py        # MongoDB data models
    ├── services.py      # Firebase, MongoDB, Gmail initialization
    ├── gmail_service.py # Gmail API operations
    ├── requirements.txt # Python dependencies
    ├── .env.example     # Environment variables template
    ├── .env             # (GITIGNORE) Your actual secrets
    ├── venv/            # Python virtual environment
    └── README.md        # This file
```

---

## 🔌 API Endpoints

### Authentication

**POST `/signup`**
```json
{
  "email": "user@example.com",
  "password": "secure_password"
}
```
Response: `{ "uid": "...", "email": "..." }`

**POST `/login`**
```json
{
  "email": "user@example.com",
  "password": "secure_password"
}
```
Response: `{ "uid": "...", "email": "..." }`

### User Profile

**GET `/user/profile`**
- Required: `Authorization: Bearer {firebase_token}`
- Response: User profile data

### Gmail Operations

**POST `/gmail/fetch-emails`**
- Required: `Authorization: Bearer {firebase_token}`
- Body: `{ "max_results": 10 }`
- Fetches emails from Gmail, extracts codes, stores in MongoDB

**GET `/gmail/messages?limit=50`**
- Required: `Authorization: Bearer {firebase_token}`
- Returns stored emails from MongoDB

**GET `/gmail/messages/{message_id}`**
- Required: `Authorization: Bearer {firebase_token}`
- Returns full email details with extracted data

### Data Extraction

**POST `/extract/codes`**
- Required: `Authorization: Bearer {firebase_token}`
- Body: `{ "text": "Your OTP is 123456" }`
- Returns extracted codes, OTPs, tokens

**GET `/extracted-data?type=otp`**
- Required: `Authorization: Bearer {firebase_token}`
- Returns all extracted data for the user

### Health Check

**GET `/health`**
- No auth required
- Returns service status

---

## 📊 MongoDB Collections

### users
```json
{
  "_id": ObjectId,
  "uid": "firebase_uid",
  "email": "user@example.com",
  "created_at": ISODate,
  "updated_at": ISODate
}
```

### emails
```json
{
  "_id": ObjectId,
  "uid": "firebase_uid",
  "message_id": "gmail_message_id",
  "subject": "Email subject",
  "sender": "sender@example.com",
  "body": "Full email body text",
  "snippet": "Preview snippet",
  "labels": ["inbox", "important"],
  "parsed_data": {...},
  "created_at": ISODate,
  "updated_at": ISODate
}
```

### extracted_data
```json
{
  "_id": ObjectId,
  "uid": "firebase_uid",
  "email_id": ObjectId,
  "data_type": "otp|code|token|link",
  "extracted_content": ["123456", ...],
  "source": "email_subject",
  "created_at": ISODate
}
```

---

## 🔐 Security Notes

1. **Never commit `.env`** - Add to `.gitignore`
2. **Firebase tokens** - Verify on protected routes
3. **Gmail credentials** - Store safely, use OAuth
4. **CORS settings** - Restrict to your domain in production
5. **Password hashing** - Firebase handles this automatically
6. **Use HTTPS** - Required in production

---

## 🎯 Frontend Integration

All HTML pages are already updated with JavaScript to communicate with the backend:

### Login Flow
1. User enters email/password in login.html
2. JavaScript sends POST to `/login`
3. User gets Firebase token
4. Token stored in localStorage
5. Redirects to home.html

### Messages Display
1. messages.html loads on page
2. JavaScript fetches stored emails from `/gmail/messages`
3. "Sync Inbox" button triggers `/gmail/fetch-emails`
4. Displays extracted codes (OTPs, tokens, etc.)

### Token Management
All API calls include: `Authorization: Bearer {firebase_token}`
- Get from Firebase SDK after login
- Store in localStorage
- Send in request headers

---

## 🛠️ Development Tips

### Debug Mode
Enable Flask debug mode in app.py (already enabled)

### Test Endpoints
Use Postman or curl:
```bash
curl -X GET http://localhost:5000/health

curl -X POST http://localhost:5000/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'
```

### Monitor Logs
Check Flask terminal for request logs and errors

### Database Inspection
Use MongoDB Compass or mongo CLI:
```bash
use remaindz
db.users.find()
db.emails.find()
```

---

## 🚫 Troubleshooting

**"Connection refused" on MongoDB**
- Ensure MongoDB is running: `mongod`
- Check MONGODB_URI in .env

**"Invalid Firebase credentials"**
- Verify JSON in FIREBASE_CREDENTIALS_JSON
- Check Firebase project exists

**"Gmail API not enabled"**
- Enable in Google Cloud Console
- Regenerate credentials.json
- Run token generation script again

**CORS errors in browser**
- Backend CORS is enabled for all origins
- Check API_BASE in frontend JS matches backend URL

---

## 📚 Additional Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [Firebase Admin SDK](https://firebase.google.com/docs/database/admin/start)
- [Gmail API Guide](https://developers.google.com/gmail/api)
- [MongoDB Python Driver](https://pymongo.readthedocs.io/)
- [Tailwind CSS](https://tailwindcss.com/)

---

## 📝 Next Steps

1. **Test the full authentication flow** signup → login → dashboard
2. **Configure Gmail API** for your account
3. **Deploy to production** (Heroku, AWS, Firebase Hosting)
4. **Add more HTML pages** integration (chatbot, calendar, settings)
5. **Implement real-time notifications** (WebSockets)
6. **Add email scheduling** and reminders

---

**Last Updated**: March 13, 2026
**Version**: 1.0
