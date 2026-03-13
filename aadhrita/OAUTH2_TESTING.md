# OAuth2 Gmail Sync - Quick Testing Guide

## Pre-Flight Checklist

✅ Confirm before testing:
- [ ] Backend running on `http://localhost:5000`
- [ ] Frontend running on `http://localhost:8000`
- [ ] MongoDB connection working
- [ ] `gmail_credentials.json` in `backend/` folder (OAuth2 format, not service account)
- [ ] Dependencies installed: `pip install -r backend/requirements.txt`
- [ ] `.env` file has correct MongoDB URI and other variables

## Step-by-Step Testing

### Test 1: Check Backend Routes Exist

Open terminal and run:

```powershell
# Check if backend is running
curl http://localhost:5000/health
# Should get: 200 response

# Check /gmail/auth exists (needs auth token)
$token = "YOUR_LOGIN_TOKEN_HERE"
curl -H "Authorization: Bearer $token" http://localhost:5000/gmail/auth
# Should get: {"auth_url": "https://...", "state": "..."}
```

### Test 2: Manual OAuth Flow (No Popup)

1. Get auth URL:
```powershell
$response = curl -H "Authorization: Bearer $token" http://localhost:5000/gmail/auth
# Copy the auth_url from response
```

2. Visit the auth_url in browser - you'll see Google login

3. Log in and click "Allow"

4. Should redirect to: `http://localhost:5000/gmail/oauth-callback?code=...&state=...`
   - Should see: "✅ Gmail Connected!" message
   - Popup closes automatically

5. Verify token saved:
```powershell
curl -H "Authorization: Bearer $token" http://localhost:5000/gmail/connected
# Should return: {"connected": true}
```

### Test 3: Frontend Sync Button (Full Flow)

1. Open `messages.html` in browser (http://localhost:8000/messages.html)
2. Make sure you're logged in (should redirect to login if not)
3. Watch browser console (F12 → Console tab)
4. Click "Sync Gmail" button at top right
5. Observe:
   - Button changes to "Syncing..." with spinner
   - If not authorized: Popup window opens to Google
   - If authorized: Directly starts syncing
   - After sync completes:
     - Button goes back to normal
     - Success message shows
     - Email list updates
     - Dashboard stats update

### Test 4: Verify Emails Synced

After successful sync:
- Check Messages page:
  - "Total Emails" stat updates
  - "With Deadlines" stat updates
  - "Categories Found" stat updates
  - Email list shows received emails
  - Emails colored by category (blue=internship, green=job, etc.)

- Check MongoDB directly:
```powershell
# Using MongoDB Compass or mongo shell
# Check users collection - should have gmail_token field
db.users.findOne({_id: "your_uid"})
# Should show: "gmail_token": { "access_token": "...", ... }

# Check emails collection - should have synced emails
db.emails.find({user_id: "your_uid"})
# Should show email documents with category, deadlines, keywords_found
```

### Test 5: Re-authorization (Token Expiry)

This tests the "need_auth" error handling:

1. Delete the token from MongoDB:
```powershell
# Using mongo shell or MongoDB Compass
db.users.updateOne(
  {_id: "your_uid"}, 
  {$unset: {gmail_token: 1}}
)
```

2. Click "Sync Gmail" again
   - Should show: "Gmail needs re-authorization"
   - Click sync again
   - Popup opens for re-auth
   - After authorization, sync should work

### Test 6: Error Scenarios

#### Popup Blocker Active
- Enable popup blocker in browser settings
- Click sync button
- Should see: "Popup window blocked. Please allow popups..."

#### Invalid Gmail Credentials
- If `gmail_credentials.json` doesn't exist or is invalid:
- Click sync → Should see: "Failed to get auth URL"
- Check backend logs for specific error

#### MongoDB Connection Down
- Stop MongoDB service
- Click sync → Should see network error
- Start MongoDB and try again

## Common Issues & Solutions

### Issue: Sync button doesn't do anything
**Cause:** Frontend/backend not connected  
**Solution:** 
```powershell
# Check backend is running
curl http://localhost:5000/health

# Check frontend can reach backend
# Open browser console and try:
# fetch('http://localhost:5000/health')
```

### Issue: "Missing code or state parameter"
**Cause:** OAuth callback didn't receive params from Google  
**Solution:** 
- Check `gmail_credentials.json` has correct redirect_uri
- Should be: `http://localhost:5000/gmail/oauth-callback`
- Verify in Google Cloud Console settings

### Issue: "Invalid or expired state"
**Cause:** State mapping was deleted (server restarted)  
**Solution:** 
- Normal if server was restarted
- User should re-authorize: Click sync again

### Issue: Token saved but sync still fails
**Cause:** Gmail API not enabled  
**Solution:**
```
1. Go to Google Cloud Console
2. Enable "Gmail API"
3. Also enable "Google People API" (optional, for contact names)
4. Restart backend
```

### Issue: "Failed to exchange code for token"
**Cause:** credentials file format wrong  
**Solution:**
```
1. Make sure gmail_credentials.json is OAUTH2 client secret
2. Should have "installed" key, not "type": "service_account"
3. Create new OAuth2 credentials (not service account)
```

## Performance Notes

- First sync might take 5-10 seconds (downloads all emails)
- Subsequent syncs are faster (only new emails)
- Max 20 emails per sync by default (configurable in frontend)
- Keywords extraction happens on backend (takes ~2 seconds for 20 emails)

## Browser Console Debugging

Open F12 → Console tab to see detailed logs:

```javascript
// Should see these messages during sync:

// Before auth check:
console.log('syncEmails called')

// During auth:
console.log('Gmail not connected, starting auth...')
console.log('Opening Gmail authorization...')

// After auth and before sync:
console.log('Authorization complete, performing sync...')

// During sync:
console.log('Syncing emails...')

// After success:
console.log('✅ Synced X emails from Gmail!')
```

## Next Steps After Testing

Once OAuth2 is working:

1. **Test Other Pages**
   - Check `home.html` dashboard shows Gmail email stats
   - Verify `calendar.html` loads email deadlines
   - Test settings page (if implemented)

2. **Test Frontend Features**
   - Click on emails to see details
   - Filter by category (internship, job, etc.)
   - Verify deadline extraction is accurate

3. **Performance Testing**
   - Sync 100+ emails
   - Check if dashboard updates smoothly
   - Monitor MongoDB disk usage

4. **Advanced Testing**
   - Test with different Gmail accounts
   - Test with Gmail filters/labels
   - Test on different browsers (Chrome, Firefox, Safari, Edge)

## Useful Commands

```powershell
# Start backend
cd d:\aadhrita\backend
python app.py

# Start Python venv (if using one)
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Check MongoDB
mongosh
# Then: use remaindz
# Then: db.users.find()

# Check app logs
Get-Content backend.log -Tail 50

# Kill stuck processes
Get-Process | Where-Object {$_.Name -eq "python"} | Stop-Process
```

## Success Criteria

✅ OAuth2 is working correctly when:
1. Message says "Opening Gmail authorization..."
2. Google login popup appears
3. After clicking "Allow", popup closes
4. Success message: "✅ Synced X emails from Gmail!"
5. Email list updates with new emails
6. Dashboard shows synced email statistics
7. Email categories (internship, job, workshop, etc.) are recognized
8. Deadline dates are extracted and displayed

## Support

If something isn't working:
1. Check backend console for Python errors
2. Check browser console (F12) for JavaScript errors
3. Verify `gmail_credentials.json` exists and is valid
4. Make sure MongoDB is running
5. Check `.env` file has correct MongoDB URI
6. Restart both frontend and backend
7. Clear browser cache (Ctrl+Shift+Delete)
