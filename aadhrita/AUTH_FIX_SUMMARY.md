# Auth Flow Fix Summary

## Overview
Fixed the complete authentication flow (signup → login → dashboard) by:
1. Removing complex Firebase REST API dependency
2. Implementing simple password hashing (bcrypt) in backend
3. Rewriting frontend form handlers for direct API calls
4. Simplifying token management with localStorage

## Problems Identified & Fixed

### Problem 1: Firebase Complexity ❌
**What was broken**: 
- signup.html and login.html were trying to call Firebase REST API (identitytoolkit.googleapis.com)
- No Firebase API key was configured (just placeholders)
- Firebase calls were failing silently, blocking entire auth flow

**Solution**: 
- Removed all Firebase REST API calls
- Implemented simple password hashing with bcrypt in backend
- Now stored hashed passwords in MongoDB instead

### Problem 2: Double Authentication ❌
**What was broken**:
```javascript
// OLD CODE - tried to auth twice
const firebaseResult = await firebaseLogin();  // Firebase REST API
const backendResult = await apiCall('/login'); // Backend API
```
- If Firebase failed, whole flow broke (even though backend could work)
- Redundant and fragile

**Solution**:
```javascript
// NEW CODE - single direct API call
const response = await fetch(`${API_BASE}/login`, {...})
```

### Problem 3: Wrong Token Verification ❌
**What was broken**:
- Backend was expecting Firebase ID tokens
- Frontend was just storing simple uids as tokens
- Mismatch between what frontend sent and backend expected

**Solution**:
- Updated backend `verify_firebase_token` to work with simple uid tokens
- Frontend stores uid in localStorage as token
- Backend validates uid against MongoDB

### Problem 4: No Password Verification ❌
**What was broken**:
```python
# OLD CODE - login endpoint
def login():
    user = User.find_by_email(email)  # Just checked if user exists
    if user:
        return {'uid': user['uid']}    # Returned uid without verifying password!
```

**Solution**:
```python
# NEW CODE - login endpoint
def login():
    user = User.find_by_email(email)
    if not User.verify_password(password, user['password']):  # Now verifies
        return {'error': 'Invalid email or password'}, 401
    return {'uid': user['uid']}
```

## Code Changes Made

### 1. Backend: models.py
**Added password hashing**:
```python
import bcrypt
import uuid

class User:
    @staticmethod
    def hash_password(password):
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    @staticmethod
    def verify_password(password, hashed_password):
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
    
    @staticmethod
    def create(email, password):
        uid = str(uuid.uuid4())
        hashed_password = User.hash_password(password)
        user = {
            'uid': uid,
            'email': email.lower().strip(),
            'password': hashed_password,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        users_collection.insert_one(user)
        return uid
```

### 2. Backend: app.py
**Updated /signup endpoint**:
```python
@app.route('/signup', methods=['POST'])
def signup():
    email = data.get('email').lower().strip()
    password = data.get('password').strip()
    
    # Check if user exists
    if User.find_by_email(email):
        return {'error': 'Email already registered'}, 409
    
    # Create user with hashed password
    uid = User.create(email=email, password=password)
    return {'uid': uid, 'email': email}, 201
```

**Updated /login endpoint**:
```python
@app.route('/login', methods=['POST'])
def login():
    email = data.get('email').lower().strip()
    password = data.get('password').strip()
    
    user = User.find_by_email(email)
    if not user or not User.verify_password(password, user['password']):
        return {'error': 'Invalid email or password'}, 401
    
    return {'uid': user['uid'], 'email': user['email']}, 200
```

**Updated token verification**:
```python
def verify_firebase_token(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        # Check if user exists with this uid
        user = User.find_by_uid(token)
        if not user:
            return {'error': 'User not found'}, 401
        
        request.uid = token
        return f(*args, **kwargs)
    return decorated_function
```

### 3. Frontend: signup.html
**Old code - Failed with Firebase**:
```javascript
// This would fail because Firebase API key wasn't set up
const authResult = await firebaseSignup(email, password);
const backendResult = await apiCall('/signup', {...});
```

**New code - Direct API call**:
```javascript
const response = await fetch(`${API_BASE}/signup`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email: email.toLowerCase().trim(), password })
});

const data = await response.json();
if (!response.ok) throw new Error(data.error);

// Store token and redirect
localStorage.setItem('auth_token', data.uid);
localStorage.setItem('user_email', email);
window.location.href = 'login.html';
```

### 4. Frontend: login.html
**Applied same pattern as signup.html**:
```javascript
// Direct fetch to /login endpoint
const response = await fetch(`${API_BASE}/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email: email.toLowerCase().trim(), password })
});

const data = await response.json();
if (!response.ok) throw new Error(data.error);

// Store token and redirect to home
localStorage.setItem('auth_token', data.uid);
localStorage.setItem('user_email', email);
window.location.href = 'home.html';
```

### 5. Backend: requirements.txt
**Added bcrypt**:
```
Flask
Flask-CORS
firebase-admin
pymongo
google-api-python-client
google-auth-httplib2
google-auth-oauthlib
python-dotenv
bcrypt
```

## Flow Diagram

```
SIGNUP FLOW:
┌─────────────────────┐
│  User enters form   │
│ (email, password)   │
└──────────┬──────────┘
           │
           v
    ┌──────────────────────────┐
    │  Frontend validation     │
    │ (email format, pwd >= 6) │
    └──────────┬───────────────┘
               │
               v
    ┌──────────────────────────┐
    │ POST /signup            │
    │ {email, password}        │
    └──────────┬───────────────┘
               │
               v
    ┌──────────────────────────┐
    │ Backend (app.py)         │
    │ 1. Check if email exists │
    │ 2. Hash password         │
    │ 3. Save to MongoDB       │
    │ 4. Generate uuid         │
    └──────────┬───────────────┘
               │
           ✅ Success
               │
               v
    ┌──────────────────────────┐
    │ Save to localStorage     │
    │ - auth_token = uid       │
    │ - user_email = email     │
    └──────────┬───────────────┘
               │
               v
    ┌──────────────────────────┐
    │ Redirect to login.html   │
    └──────────────────────────┘


LOGIN FLOW:
┌─────────────────────┐
│  User enters form   │
│ (email, password)   │
└──────────┬──────────┘
           │
           v
    ┌──────────────────────────┐
    │  Frontend validation     │
    │ (email format, pwd >= 6) │
    └──────────┬───────────────┘
               │
               v
    ┌──────────────────────────┐
    │ POST /login              │
    │ {email, password}        │
    └──────────┬───────────────┘
               │
               v
    ┌──────────────────────────┐
    │ Backend (app.py)         │
    │ 1. Find user by email    │
    │ 2. Verify password hash  │
    │ 3. Return uid            │
    └──────────┬───────────────┘
               │
         ✅ Success
               │
               v
    ┌──────────────────────────┐
    │ Save to localStorage     │
    │ - auth_token = uid       │
    │ - user_email = email     │
    └──────────┬───────────────┘
               │
               v
    ┌──────────────────────────┐
    │ Redirect to home.html    │
    └──────────────────────────┘


PROTECTED ROUTE FLOW (home.html):
┌─────────────────────┐
│ home.html loaded    │
│ requireAuth() guard  │
└──────────┬──────────┘
           │
           v
    ┌──────────────────────────┐
    │ Check localStorage       │
    │ auth_token exists?       │
    └──────────┬───────────────┘
               │
      ✅ Yes / ❌ No
               │
         ┌─────┴─────┐
         │           │
         v           v
    ✅ Continue   ❌ Redirect to
       (show       login.html
       profile)
```

## Database Schema (Before and After)

### BEFORE (Broken)
```javascript
Users collection:
{
  _id: ObjectId(...),
  uid: "firebase-uid-string",
  email: "test@example.com",
  // Password NOT stored - relied on Firebase
  created_at: ISODate(...)
}
```

### AFTER (Fixed)
```javascript
Users collection:
{
  _id: ObjectId(...),
  uid: "uuid-1234...",  // Generated by Python
  email: "test@example.com",
  password: "$2b$12$..." // Bcrypt hash - secure
  created_at: ISODate(...)
}
```

## What Now Works

✅ **Signup Flow**:
- User fills form with email and password
- Frontend validates input
- Direct API call to backend `/signup`
- Backend hashes password and saves to MongoDB
- Success message shown, redirected to login

✅ **Login Flow**:
- User fills form with email and password
- Frontend validates input
- Direct API call to backend `/login`
- Backend verifies password against hash
- Token stored in localStorage
- Redirected to home page with profile displayed

✅ **Protected Routes**:
- home.html checks for auth_token in localStorage
- Redirects to login if token missing
- Shows user profile using auth_token

✅ **Logout**:
- Clears localStorage
- Redirects to login page

✅ **Data Persistence**:
- All user data properly saved to MongoDB
- Passwords securely hashed with bcrypt
- No Firebase dependency needed

## Testing the Fix

See [TESTING_GUIDE.md](./TESTING_GUIDE.md) for step-by-step:
1. How to set up MongoDB
2. How to start backend
3. How to test signup → login → dashboard flow
4. Troubleshooting common issues

## Summary of Changes

| Component | Old Problem | Fix Applied |
|-----------|------------|------------|
| **Frontend Auth** | Firebase REST API calls failing | Direct fetch to backend API |
| **Backend /signup** | Using Firebase SDK to create user | Bcrypt password hashing + MongoDB storage |
| **Backend /login** | Not verifying password | Password hash verification with bcrypt |
| **Token Verification** | Expected Firebase ID tokens | Works with simple uid tokens |
| **Database** | No password field | Stores bcrypt-hashed passwords |
| **Dependencies** | Missing bcrypt | Added to requirements.txt |

## Result
Authentication flow now fully functional without Firebase complexity. Signup creates user with secure password, login verifies credentials, and protected pages verify authorization token.
