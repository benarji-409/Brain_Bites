# 🔐 Firebase & Auth Setup Guide

## Overview
This guide helps you configure Firebase Authentication for Remaindz and connect it with the backend.

---

## Step 1: Create a Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Click **"Create a project"** 
3. Enter project name (e.g., "Remaindz")
4. Accept the default settings
5. Click **Create**

---

## Step 2: Enable Authentication

1. In Firebase Console, select your project
2. Go to **Authentication** (left sidebar)
3. Click **"Get started"**
4. Select **Email/Password** provider
5. Enable it and click **Save**

---

## Step 3: Get Your Web API Key

1. In Firebase Console, go to **Project Settings** (⚙️ icon)
2. Go to **Your apps** section
3. If no web app exists, click **"</>'' Web** to create one
4. Copy your **apiKey** (you'll need this)
5. Also copy these values:
   - `authDomain`
   - `projectId`
   - `storageBucket`
   - `messagingSenderId`
   - `appId`

---

## Step 4: Update auth.js Configuration

Open [auth.js](auth.js) and update the `FIREBASE_CONFIG` object:

```javascript
const FIREBASE_CONFIG = {
    apiKey: "YOUR_API_KEY",           // ← from Firebase Console
    authDomain: "your-project.firebaseapp.com",
    projectId: "your-project-id",
    storageBucket: "your-project.appspot.com",
    messagingSenderId: "123456789",
    appId: "1:123456789:web:abcdef"
};
```

---

## Step 5: Update HTML Pages

Each HTML page that needs the API key also has a placeholder. You can either:

### Option A: Update auth.js (Recommended)
Just update the `FIREBASE_CONFIG` in `auth.js` once, and all pages will use it.

### Option B: Update each HTML file
In each HTML file, find this line and update it:
```javascript
FIREBASE_CONFIG.apiKey = "YOUR_API_KEY_HERE";
```

Change it to:
```javascript
FIREBASE_CONFIG.apiKey = "AIzaXXXXXXXXXXXXXXXXXXXXXXXX";
```

---

## Step 6: Get Firebase Service Account (for Backend)

1. In Firebase Console, go to **Project Settings** → **Service Accounts**
2. Click **Generate new private key**
3. A JSON file will download
4. Copy the entire JSON content

---

## Step 7: Update .env File

In `backend/.env`, add your Firebase credentials:

```env
MONGODB_URI=mongodb://localhost:27017/remaindz
FIREBASE_CREDENTIALS_JSON={"type":"service_account","project_id":"your-project-id",...}
MODEL_API_KEY=your_api_key_here
```

⚠️ **Security**: Never commit `.env` to GitHub. Add it to `.gitignore`.

---

## Step 8: Test the Setup

### 1. Start MongoDB
```powershell
# Make sure MongoDB is running
mongod
```

### 2. Start Flask Backend
```powershell
cd backend
pip install -r requirements.txt
python app.py
```

Server should run on: `http://localhost:5000`

### 3. Test Health Check
```
http://localhost:5000/health
```

Should return:
```json
{"status": "healthy"}
```

### 4. Open Frontend
Open `index.html` in your browser or use a local web server:
```powershell
# Python 3
python -m http.server 8000

# Then visit: http://localhost:8000
```

---

## Step 9: Test Authentication Flow

### Sign Up
1. Click **Sign Up** on the home page
2. Enter:
   - Full Name: Your Name
   - Email: test@example.com
   - Password: TestPassword123 (min 8 chars)
3. Check the box to agree to terms
4. Click **Sign Up**

**Expected**: Account created in Firebase + MongoDB, then redirected to login

### Login
1. Enter your email and password
2. Click **Login**

**Expected**: Token stored in localStorage, redirected to dashboard

### Verify in Database
```bash
# Check MongoDB
mongo
use remaindz
db.users.find()
```

Should show your user record:
```json
{
  "_id": ObjectId(...),
  "uid": "firebase_uid_here",
  "email": "test@example.com",
  "created_at": ISODate(...)
}
```

---

## Step 10: Test Gmail Integration

### Prerequisites
1. Enable Gmail API in [Google Cloud Console](https://console.cloud.google.com/)
2. Download OAuth 2.0 credentials (Desktop App)
3. Save as `credentials.json` in `backend/` folder
4. Run this script to generate `token.json`:

```python
# backend/generate_gmail_token.py
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
creds = flow.run_local_server(port=0)

with open('token.json', 'w') as token:
    token.write(creds.to_json())

print("✅ Gmail authenticated! token.json created")
```

Run it:
```powershell
python backend/generate_gmail_token.py
```

### Test Messages Page
1. Login to the app
2. Go to **Messages** page
3. Click **Sync Inbox** button
4. Your Gmail emails should appear with extracted codes (OTPs, verification codes, etc.)

---

## Troubleshooting

### ❌ "Firebase is not defined"
**Solution**: Make sure Firebase SDK is loaded BEFORE auth.js:
```html
<script src="https://www.gstatic.com/firebasejs/10.7.0/firebase-app.js"></script>
<script src="https://www.gstatic.com/firebasejs/10.7.0/firebase-auth.js"></script>
<script src="auth.js"></script>
```

### ❌ "Email already exists"
**Solution**: That email was already signed up. Use a different email or delete the user from Firebase Console.

### ❌ "CORS error"
**Solution**: Make sure the Flask backend is running with CORS enabled (it is by default).

### ❌ "No connection to localhost:5000"
**Solution**: Start the Flask server:
```powershell
cd backend
python app.py
```

### ❌ "Gmail emails not showing"
**Solution**: 
1. Make sure you've authorized Gmail API
2. Check that `token.json` exists in `backend/` folder
3. Check MongoDB has email records: `db.emails.find()`

---

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| "Password too weak" | Use at least one uppercase, one number, 8+ chars |
| "Invalid API key" | Copy exact key from Firebase Console |
| "User logged in but blank profile" | Check MongoDB has user record |
| "Emails not syncing" | Make sure Gmail API is enabled + authorized |
| "Extracted codes not showing" | Check email body contains patterns (OTP, links, etc.) |

---

## Security Checklist

- ✅ `.env` file added to `.gitignore`
- ✅ API key only in environment variables
- ✅ HTTPS in production (use Firebase Hosting)
- ✅ Firebase rules restrict user access to own data
- ✅ Tokens expire after login session
- ✅ Gmail credentials stored securely

---

## Next Steps

1. ✅ Test signup/login flow
2. ✅ Verify data in MongoDB
3. ✅ Test Gmail inbox sync
4. ✅ Update other pages (calendar, chatbot, settings) with auth
5. ✅ Deploy to production (Firebase Hosting + Heroku backend)

---

## Support

For issues:
1. Check browser console for errors (F12)
2. Check Flask server logs
3. Check MongoDB connection
4. Verify Firebase credentials are correct

**Last Updated**: March 13, 2026
**Version**: 1.0
