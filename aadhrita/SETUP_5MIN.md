# 🚀 5-Minute Setup (DO THIS NOW)

Follow these exact steps. Should take 5 minutes max.

---

## ⏱️ Step 1: Get Firebase API Key (2 minutes)

### Go to Firebase Console

1. Open https://console.firebase.google.com/
2. Click your project (or create new if needed)
3. Click **⚙️ Project Settings** (top right)
4. Go to **Your Apps** section
5. Look for Web app or click **</> Add app**
6. Copy these 7 values:

```
apiKey: 
authDomain: 
projectId: 
storageBucket: 
messagingSenderId: 
appId: 
```

---

## ⏱️ Step 2: Update auth.js (1 minute)

Open `auth.js` and scroll to line 4-12.

**BEFORE:**
```javascript
const FIREBASE_CONFIG = {
    apiKey: "YOUR_API_KEY",
    authDomain: "your-project.firebaseapp.com",
    ...
};
```

**AFTER:** Paste your actual values:
```javascript
const FIREBASE_CONFIG = {
    apiKey: "AIzaSyDXXXXXXXXXXXXXXXXXXXX",
    authDomain: "myproject-1234.firebaseapp.com",
    projectId: "myproject-1234",
    storageBucket: "myproject-1234.appspot.com",
    messagingSenderId: "123456789012",
    appId: "1:123456789012:web:abcdef1234567890"
};
```

Save the file.

---

## ⏱️ Step 3: Start Backend (2 minutes)

Open PowerShell and run:

```powershell
cd d:\aadhrita\backend
pip install -r requirements.txt
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
```

✅ Leave this running!

---

## ⏱️ Step 4: Test It (2 minutes)

In your browser, open:
```
file:///d:/aadhrita/index.html
```

Or if you want a web server:
```powershell
# Open new PowerShell window
cd d:\aadhrita
python -m http.server 8000
# Visit: http://localhost:8000
```

---

## ✅ Now You Can:

1. **Click Sign Up**
2. Enter any email and password
3. Click **Sign Up** button
4. Should redirect to **Login page**
5. Login with same credentials
6. ✅ You're on the **Dashboard!**

---

## 🎉 That's It!

You now have a working full-stack app with:
- ✅ User signup/login
- ✅ Secure tokens
- ✅ Database storage
- ✅ Protected pages

---

## 📋 Next (When You're Ready)

1. Test the other pages (Messages, Settings, Calendar, Chatbot)
2. Click avatar to logout
3. Check MongoDB for your user:
   ```powershell
   mongo
   use remaindz
   db.users.find()
   ```

---

## ⚠️ If Something Doesn't Work

### "Page is blank"
- Check browser console: **F12 → Console**
- Look for red error messages

### "Cannot connect to localhost:5000"
- Make sure Flask is still running in first PowerShell

### "Email already exists"
- Use a different email address

### "Firestore errors"
- Your Firebase config might be wrong
- Copy values again carefully

---

**Need more details?** See:
- [QUICKSTART.md](QUICKSTART.md) - Full walkthrough
- [FIREBASE_SETUP.md](FIREBASE_SETUP.md) - Firebase details
- [backend/README.md](backend/README.md) - API documentation

---

**🎯 Goal**: Get signup/login working in 5 minutes ✅
