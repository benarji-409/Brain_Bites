# Remaindz - Complete Setup Guide

## 🚀 Quick Start (3 minutes)

### 1. Start Backend Server
```powershell
cd d:\aadhrita\backend
python app.py
```
✅ Should show: `* Running on http://127.0.0.1:5000`

### 2. Start Frontend Server
```powershell
cd d:\aadhrita
python -m http.server 8000
```
✅ Should show: `Serving HTTP on 0.0.0.0 port 8000`

### 3. Test Everything
Open browser to: **http://localhost:8000/test.html**

Click buttons in order:
1. **Create Test Account** → Should show ✅ success
2. **Test Login** → Should show ✅ success
3. **Open Remaindz App** → Go to login page

### 4. Use the App
- **Signup**: http://localhost:8000/signup.html
- **Login**: http://localhost:8000/login.html (use test@example.com / test123456)
- **Dashboard**: http://localhost:8000/home.html
- **Gmail Sync**: http://localhost:8000/messages.html

## 📧 Gmail Integration Setup

### Required: Gmail Credentials
You need `gmail_credentials.json` in the `backend/` folder.

**Get it from Google Cloud Console:**
1. Go to https://console.cloud.google.com/
2. Create new project or select existing
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop application)
5. Download and save as `backend/gmail_credentials.json`

### Gmail Sync Flow
1. Login to Remaindz
2. Go to Messages page
3. Click "Sync Gmail"
4. Google login popup appears
5. Authorize the app
6. Emails are extracted and categorized
7. View dashboard with stats and deadlines

## 🔧 Troubleshooting

### "It is not secure try another way"
- **Cause**: Opening HTML files directly (file:// protocol)
- **Fix**: Always use http://localhost:8000/ URLs

### "CORS error" or "Failed to fetch"
- **Cause**: Backend server not running
- **Fix**: Start backend with `python app.py`

### "Invalid email or password"
- **Cause**: Wrong credentials or account doesn't exist
- **Fix**: Use test account or create new account

### Gmail sync not working
- **Cause**: Missing `gmail_credentials.json`
- **Fix**: Add OAuth credentials file

### Passkey prompts
- **Cause**: Browser WebAuthn interference
- **Fix**: Use incognito mode or different browser

## 📊 Features Working

✅ **User Authentication** (signup/login with bcrypt)
✅ **MongoDB Storage** (users, emails, extracted data)
✅ **Gmail OAuth Integration** (user-authorized access)
✅ **Email Keyword Extraction** (internship, job, workshop, webinar, event)
✅ **Deadline Detection** (automatic date extraction)
✅ **Dashboard & Charts** (email statistics visualization)
✅ **Email Categories** (color-coded by type)
✅ **Responsive UI** (works on mobile/desktop)

## 🛠️ Tech Stack

- **Backend**: Python Flask + MongoDB
- **Frontend**: HTML/CSS/JavaScript (Tailwind CSS)
- **Auth**: bcrypt password hashing
- **Gmail API**: OAuth2 user authorization
- **Charts**: Chart.js for visualizations

## 📝 API Endpoints

- `POST /signup` - Create account
- `POST /login` - Authenticate user
- `GET /gmail/auth` - Start Gmail OAuth
- `POST /gmail/sync` - Sync emails
- `GET /gmail/emails` - Get stored emails
- `GET /gmail/dashboard` - Get statistics

## 🎯 What the App Does

1. **User Management**: Secure signup/login with password hashing
2. **Gmail Integration**: OAuth-authorized access to user emails
3. **Smart Extraction**: Automatically detects:
   - Email categories (job, internship, workshop, etc.)
   - Deadlines and dates
   - Keywords and patterns
4. **Data Storage**: Saves everything in MongoDB
5. **Visualization**: Dashboard with charts and statistics
6. **Email Management**: Filter and view emails by category

## 🚨 Common Issues & Solutions

### Backend won't start
```bash
# Check Python version
python --version  # Should be 3.8+

# Install dependencies
cd backend
pip install -r requirements.txt

# Check MongoDB
# Make sure MongoDB is running locally
```

### Frontend not loading
```bash
# Start frontend server
cd d:\aadhrita
python -m http.server 8000

# Open in browser
http://localhost:8000/login.html
```

### Gmail sync fails
```bash
# Check credentials file exists
ls backend/gmail_credentials.json

# Verify Gmail API enabled in Google Cloud
# Check redirect URI: http://localhost:5000/gmail/oauth-callback
```

## 🎉 Success Checklist

- [ ] Backend running on port 5000
- [ ] Frontend running on port 8000
- [ ] Can create account
- [ ] Can login successfully
- [ ] Gmail sync works (with proper credentials)
- [ ] Emails show in dashboard
- [ ] Categories and deadlines extracted
- [ ] Charts display statistics

**If everything works, you have a fully functional email extraction and management system!** 🎊</content>
<parameter name="filePath">d:\aadhrita\README.md