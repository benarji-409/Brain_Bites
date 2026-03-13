# Quick Start - 5 Minutes to Working Auth

## What You Need To Do

### 1. Install Backend Dependencies (1 minute)
```bash
cd backend
pip install -r requirements.txt
```

### 2. Set Up MongoDB (2 minutes)

#### Option A: Cloud MongoDB (Recommended - Easiest)
1. Go to https://www.mongodb.com/cloud/atlas
2. Create free account
3. Create free cluster
4. Get connection string (looks like: `mongodb+srv://user:pass@cluster.mongodb.net/aadhrita`)
5. Create `backend/.env` file:
```env
MONGODB_URI=mongodb+srv://YOUR_USER:YOUR_PASSWORD@YOUR_CLUSTER.mongodb.net/aadhrita
```

#### Option B: Local MongoDB
1. Install MongoDB locally
2. Run: `mongod`
3. Create `backend/.env` file:
```env
MONGODB_URI=mongodb://localhost:27017/aadhrita
```

### 3. Start Backend Server (1 minute)
```bash
cd backend
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
 * Press CTRL+C to quit
```

### 4. Open Frontend (1 minute)
Open in browser: **index.html**

(Or start a local server: `python -m http.server 8000`, then open `http://localhost:8000`)

## Test It (< 1 minute)

### Signup Test
1. Click "Sign Up"
2. Enter any email: `test@example.com`
3. Enter password: `password123`
4. Check "I agree to terms"
5. Click "Sign Up"
6. ✅ Should redirect to login after 1.5 seconds

### Login Test
1. Enter same email: `test@example.com`
2. Enter same password: `password123`
3. Click "Sign In"
4. ✅ Should redirect to home.html with your profile showing

### Verify Data
**In MongoDB (Atlas Web or Local Shell)**:
```javascript
use aadhrita
db.users.find()
```

Should show your user with hashed password stored.

## Common Issues

### "Cannot GET /signup" Error
- Backend not running
- Solution: Run `cd backend && python app.py`

### "MONGODB_URI is not set" Error
- Missing .env file
- Solution: Create `backend/.env` with correct MONGODB_URI

### Login says "User not found"
- Password hashing issue  
- Solution: Make sure bcrypt is installed: `pip install bcrypt`

### Stuck on loading screen
- Check console (F12) for errors
- Check backend logs in terminal
- Make sure MongoDB is running

## What Works Now

✅ Signup with email/password → saves to MongoDB
✅ Login with email/password → verifies password  
✅ Redirects to home page → shows profile
✅ Logout → clears token
✅ All data stored securely in MongoDB

## Files Changed

```
frontend/
├── signup.html (FIXED - direct API calls)
├── login.html (FIXED - direct API calls)
├── auth.js (simplified)
└── home.html (uses token verification)

backend/
├── app.py (FIXED - bcrypt password hashing)
├── models.py (FIXED - password storage & verification)
└── requirements.txt (ADDED bcrypt)
```

## All Done! 🎉

Your complete auth system is ready:
- **Signup works**: Creates user with encrypted password
- **Login works**: Verifies password and returns token
- **Protected routes work**: Checks for valid token
- **Data persists**: Everything stored in MongoDB

Need more details? See:
- [AUTH_FIX_SUMMARY.md](./AUTH_FIX_SUMMARY.md) - What was changed and why
- [TESTING_GUIDE.md](./TESTING_GUIDE.md) - Detailed testing steps
