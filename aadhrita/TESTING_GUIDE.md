# Testing Guide - Complete Auth Flow

## What Was Fixed

### Backend Changes (`backend/app.py`)
- ✅ **Removed Firebase dependency** from signup/login (now uses bcrypt for password hashing)
- ✅ **Updated /signup endpoint** to accept email and password, store hashed password in MongoDB
- ✅ **Updated /login endpoint** to verify password against stored hash
- ✅ **Simplified token verification** to work with simple uid tokens instead of Firebase tokens
- ✅ **Added bcrypt** to requirements.txt for secure password hashing

### Database Changes (`backend/models.py`)
- ✅ **Updated User model** to hash passwords with bcrypt
- ✅ **Added password hashing methods** (hash_password, verify_password)
- ✅ **Changed User.create()** to accept email and password (generates uuid for uid)
- ✅ **Added automatic password hashing** in User.create()

### Frontend Changes (`signup.html` and `login.html`)
- ✅ **Removed Firebase REST API calls** from both signup and login pages
- ✅ **Updated signup form** to make direct fetch call to `/signup` endpoint with email and password
- ✅ **Updated login form** to make direct fetch call to `/login` endpoint with email and password
- ✅ **Simplified authentication flow** - no Firebase SDK needed
- ✅ **Added proper error handling** with user-friendly messages
- ✅ **Added console logging** for debugging API requests

## Setup Instructions

### Step 1: Update Backend Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### Step 2: Verify MongoDB is Running
The easiest way is to use MongoDB Atlas (cloud):
1. Go to https://www.mongodb.com/cloud/atlas
2. Create a free account
3. Create a cluster
4. Get your connection string (looks like: `mongodb+srv://username:password@cluster.mongodb.net/aadhrita`)

Or use local MongoDB:
```bash
# Install MongoDB if not already installed
# Then run:
mongod
```

### Step 3: Create `.env` File
In the `backend/` directory, create a `.env` file:
```env
# MongoDB Connection String
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/aadhrita

# Gmail API (optional for now)
GMAIL_CREDENTIALS_PATH=./credentials.json
```

### Step 4: Start the Backend Server
```bash
cd backend
python app.py
```
You should see:
```
 * Running on http://127.0.0.1:5000
```

### Step 5: Open Frontend
Open the `index.html` file in your browser (or serve it with a local web server)

## Testing the Flow

### Test Signup
1. Click **"Sign Up"** button on home page
2. Go to signup.html
3. Enter:
   - Email: `test@example.com`
   - Password: `password123`
   - Name: `Test User`
   - Check "I agree to the terms"
4. Click **"Sign Up"**
5. **Expected**: 
   - See success message ✅
   - Redirected to login.html after 1.5 seconds
   - Check console (F12) for logs of API call

### Test Login
1. On login.html, enter:
   - Email: `test@example.com`
   - Password: `password123`
2. Click **"Sign In"**
3. **Expected**:
   - See success message ✅
   - Redirected to home.html after 1.5 seconds
   - Check console for logs showing successful login

### Test Logout
1. On home.html, click **"Log Out"** button
2. **Expected**:
   - Redirected back to login.html
   - localStorage cleared

### Verify Data in Database
Open MongoDB Atlas (or local MongoDB):
```javascript
// In MongoDB shell/compass
use aadhrita
db.users.find()
```
You should see:
```javascript
{
  _id: ObjectId(...),
  uid: "uuid-string",
  email: "test@example.com",
  password: "$2b$12$...(hashed password)...",
  created_at: ISODate(...),
  updated_at: ISODate(...)
}
```

## Troubleshooting

### "Cannot GET /signup" or "API call failed"
**Problem**: Backend server not running
**Solution**: 
1. Make sure you ran `python app.py` in the backend folder
2. Check that `http://localhost:5000` is accessible in browser

### "MONGODB_URI is not set" or "MongoClient error"
**Problem**: MongoDB connection string not configured
**Solution**:
1. Create a `.env` file in backend folder with correct MONGODB_URI
2. Restart backend server

### "Email already registered" on signup
**Problem**: User already exists in database
**Solution**: Use a different email or delete the user from MongoDB:
```javascript
use aadhrita
db.users.deleteOne({email: "test@example.com"})
```

### "Invalid email or password" on login
**Problem**: Wrong credentials or user doesn't exist
**Solution**:
1. Check that you signed up with the email first
2. Make sure database has the user (use MongoDB to verify)
3. Check console for detailed error message

### "Logged in but won't show profile" on home.html
**Problem**: Protected route failing
**Solution**:
1. Check browser console (F12) for errors
2. Verify localStorage has `auth_token` set (should show in DevTools > Application > Storage)
3. Check backend server logs for authorization errors

## Testing Checklist

- [ ] Backend server starts without errors (`python app.py`)
- [ ] MongoDB connection works (can see connection log)
- [ ] Signup succeeds with new user
- [ ] User appears in MongoDB after signup
- [ ] Login succeeds with correct credentials
- [ ] Login fails with incorrect password
- [ ] Signup fails with existing email
- [ ] Logout clears tokens and redirects
- [ ] Protected pages (home.html) show user profile
- [ ] Console shows "API successful" messages

## Common Issues & Solutions

### Console shows "API is not connected properly"
- Check backend is running on port 5000
- Check API_BASE in auth.js is `http://localhost:5000`
- Check browser console for CORS errors

### Password not being verified on login
- Make sure bcrypt is installed: `pip install bcrypt`
- Check verify_password logic in models.py
- Verify hashed password is stored in MongoDB

### Data not saving to MongoDB
- Check MONGODB_URI is correct and database is running
- Check MongoDB user has permissions to database
- Look for MongoDB connection errors in backend logs

## Next Steps (Optional)

Once signup/login works:
1. **Test Gmail Integration** (if you have Gmail API set up)
   - Go to messages.html
   - Click "Sync Gmail"
   - Check if emails appear

2. **Test Other Features**
   - Settings page (not yet implemented)
   - Calendar page (not yet implemented)
   - Chat bot page (not yet implemented)

3. **Deployment**
   - Backend: Deploy to Heroku, AWS, Google Cloud
   - Frontend: Deploy to Netlify, GitHub Pages, Vercel
   - Update API_BASE URL in auth.js to production backend URL

## Quick Commands Reference

```bash
# Install backend dependencies
cd backend && pip install -r requirements.txt

# Start backend
cd backend && python app.py

# Open frontend
# Open index.html in browser or serve with:
python -m http.server 8000  # Then open http://localhost:8000

# Test API directly with curl
curl -X POST http://localhost:5000/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'

curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'

# Check MongoDB
# Remember to install MongoDB compass or use online MongoDB shell
```

## Success Criteria

You'll know everything is working when:
1. ✅ Can sign up with new email and password
2. ✅ Data appears in MongoDB immediately after signup
3. ✅ Can log in with correct credentials
4. ✅ Get redirected to home.html with user profile showing
5. ✅ localStorage shows auth_token and user_email
6. ✅ Console shows "API successful" messages (no errors)
7. ✅ Logout works and redirects to login.html
