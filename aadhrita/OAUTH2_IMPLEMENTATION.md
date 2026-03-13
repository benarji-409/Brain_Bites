# OAuth2 Gmail Implementation Guide

## Overview
This document describes the OAuth2 authentication flow implemented for Gmail integration in Remaindz. Users can now authorize the app to access their Gmail account directly, instead of relying on a service account.

## Architecture

### OAuth2 Flow Diagram
```
User clicks "Sync Gmail"
         ↓
Frontend checks if Gmail connected
         ↓
If not connected:
  - Frontend calls /gmail/auth
  - Backend generates OAuth URL + stores state→uid mapping
  - Frontend opens popup to Google login
  - User authorizes app
  - Google redirects to /gmail/oauth-callback
  - Backend exchanges code for token + saves to MongoDB
  - Popup closes automatically
         ↓
Frontend calls /gmail/sync
         ↓
Backend uses stored token to fetch emails from Gmail
         ↓
Emails processed, stored, displayed in dashboard
```

## Key Files Modified

### 1. Backend: `app.py`
**Changes:**
- Added global `oauth_state_map` dictionary to track OAuth states
- Added `/gmail/auth` endpoint (GET, requires auth token)
  - Generates OAuth URL
  - Stores state→uid mapping
  - Returns `{auth_url, state}` to frontend
- Added `/gmail/oauth-callback` endpoint (GET, public)
  - Receives redirect from Google with code + state
  - Looks up uid from state mapping
  - Exchanges code for access token
  - Saves token to user document in MongoDB
  - Returns styled HTML page that auto-closes
- Modified `/gmail/sync` endpoint (POST)
  - Checks if user has saved Gmail token
  - Returns `{need_auth: true}` if token missing
  - Uses OAuth token to fetch emails if token exists

### 2. Backend: `models.py` - User Class
**New Methods:**
- `save_gmail_token(uid, token_dict)` - Stores OAuth token in user document
- `get_gmail_token(uid)` - Retrieves OAuth token for user
- `gmail_connected(uid)` - Checks if user has authorized Gmail

**MongoDB Schema Updates:**
- Users collection now has:
  - `gmail_token`: Dict containing access_token, refresh_token, expiry
  - `gmail_connected`: Boolean flag for quick connection check

### 3. Backend: `gmail_service.py`
**New Functions:**
- `get_gmail_oauth_url(client_secret_file)` - Generates Google OAuth URL
- `exchange_code_for_token(code)` - Exchanges auth code for access token
- `get_gmail_service_oauth(gmail_token_dict)` - Builds Gmail service from stored token

**Removed:**
- Old `get_gmail_service()` function that used service account

### 4. Frontend: `messages.html`
**New JavaScript Functions:**
- `syncEmails()` - Main sync button handler
  - Checks `/gmail/connected` to see if authorized
  - Calls `startGmailAuth()` if needed
  - Calls `performSync()` to fetch emails
- `startGmailAuth(token)` - Opens OAuth popup
  - Fetches `/gmail/auth` to get auth_url
  - Opens popup window to Google login
  - Waits for user to authorize and popup to close
  - 5-minute timeout if user cancels
- `performSync(token)` - Fetches emails after auth
  - Calls `/gmail/sync` with stored token
  - Handles `need_auth` error (token expired)
  - Updates dashboard and email list

## API Endpoints

### GET /gmail/auth
**Authentication:** Required (Bearer token)
**Request:** None
**Response:**
```json
{
  "auth_url": "https://accounts.google.com/o/oauth2/v2/auth?...",
  "state": "random_state_string"
}
```
**Purpose:** Initiates OAuth flow, returns URL for user to visit

### GET /gmail/oauth-callback
**Authentication:** None (public, called by Google)
**Query Parameters:**
- `code` - Authorization code from Google
- `state` - State parameter to match with stored mapping
**Response:** HTML page that closes popup
**Purpose:** Google redirects here after user authorizes

### GET /gmail/connected
**Authentication:** Required (Bearer token)
**Request:** None
**Response:**
```json
{
  "connected": true/false
}
```
**Purpose:** Check if user has Gmail authorization

### POST /gmail/sync
**Authentication:** Required (Bearer token)
**Request:**
```json
{
  "max_results": 20
}
```
**Response (Success):**
```json
{
  "processed": true,
  "count": 15,
  "emails": [...],
  "categories": {...}
}
```
**Response (Needs Auth):**
```json
{
  "error": "Gmail not connected",
  "need_auth": true
}
```
**Purpose:** Syncs emails from Gmail using stored OAuth token

## Setup Requirements

### 1. Gmail Credentials File
You need `gmail_credentials.json` in the `backend/` directory (OAuth2 client secret, NOT service account):

```json
{
  "installed": {
    "client_id": "your-client-id.apps.googleusercontent.com",
    "project_id": "your-project",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "client_secret": "your-client-secret",
    "redirect_uris": ["http://localhost:5000/gmail/oauth-callback"]
  }
}
```

### 2. Google Cloud Setup
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create OAuth 2.0 credentials (Desktop application)
3. Add redirect URI: `http://localhost:5000/gmail/oauth-callback`
4. Download credentials and save as `gmail_credentials.json`

### 3. Dependencies
Ensure these packages are in `requirements.txt`:
```
google-auth-oauthlib
google-auth-httplib2
google-api-python-client
```

Install with: `pip install -r backend/requirements.txt`

## User Experience Flow

### First Time Gmail Sync
1. User opens Messages page
2. Clicks "Sync Gmail" button
3. Button shows "Opening Gmail authorization..."
4. Popup window opens to Google login page
5. User logs in and authorizes app
6. Popup closes automatically (after ~1.5 seconds)
7. Emails beginning syncing
8. Dashboard updates with email count, categories, deadlines

### Subsequent Syncs
1. User clicks "Sync Gmail" button
2. App checks if Gmail is already connected
3. Since connected, directly syncs emails
4. No popup needed
5. Dashboard updates immediately

### If Token Expires
- `/gmail/sync` returns `{need_auth: true}`
- Frontend detects this and shows "Gmail needs re-authorization"
- User clicks sync again to re-authorize
- Process repeats from "First Time Gmail Sync"

## Error Handling

### Backend Errors
- **Invalid state**: Returns 400 with "Invalid or expired state"
- **Missing code/state**: Returns 400 with error message
- **Token exchange failure**: Returns 500 with error details
- **Gmail API error**: `/gmail/sync` returns error with details

### Frontend Errors
- **Popup blocked**: User informed to allow popups
- **Authorization timeout**: 5-minute timeout with error message
- **Network error**: Caught and displayed to user
- **Token expired**: Re-authorization requested

## Security Considerations

1. **State Parameter**: Prevents CSRF attacks by validating state before saving token
2. **State Mapping**: Stored in memory, matches state to user ID
3. **Token Storage**: Stored encrypted in MongoDB (user can add encryption layer)
4. **Redirect URI**: Must exactly match Google Cloud settings
5. **Bearer Token**: All auth-required endpoints need valid user token
6. **Token Refresh**: Automatically refreshed if expired (handled by google-auth-oauthlib)

## Troubleshooting

### "Gmail needs re-authorization" message
- User's OAuth token has expired or been revoked
- Solution: Click "Sync Gmail" button again to re-authorize

### Popup doesn't open
- Browser has popup blocker enabled
- Solution: Allow popups for localhost

### "Invalid or expired state" error
- OAuth state mapping doesn't exist (server restarted, stale token)
- Solution: User should try sync again, will generate new state

### "Failed to exchange code for token"
- Gmail credentials file is invalid or incorrect
- Solution: Verify `gmail_credentials.json` is proper OAuth2 format (not service account)

### Emails not syncing after authorization
- Gmail API not enabled in Google Cloud project
- Solution: Enable Gmail API in Google Cloud Console

### Token not being saved
- MongoDB connection issue
- User.save_gmail_token() failing
- Solution: Check MongoDB is running and connected

## Testing the OAuth Flow

### 1. Test Auth Check
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:5000/gmail/connected
```
Expected: `{"connected": false}` initially

### 2. Test Auth URL Generation
```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:5000/gmail/auth
```
Expected: `{"auth_url": "https://...", "state": "..."}`

### 3. Manual OAuth Flow
1. Copy the `auth_url` from above response
2. Visit in browser: `https://accounts.google.com/...`
3. Authorize the app
4. You'll be redirected to: `http://localhost:5000/gmail/oauth-callback?code=...&state=...`
5. Check if token was saved: `curl ... /gmail/connected` should return `true`

### 4. Test Gmail Sync
```bash
curl -X POST -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"max_results": 5}' \
  http://localhost:5000/gmail/sync
```
Expected: Emails array with extracted metadata

## Performance Optimization

- **State cleanup**: States are removed after use (via `.pop()`)
- **Token refresh**: Only refreshes if within 5 minutes of expiry
- **Batch processing**: Emails processed in batches for efficiency
- **MongoDB indexing**: Consider adding indexes on `emails.status` and `emails.from`

## Future Enhancements

1. **Token encryption**: Store tokens encrypted in MongoDB
2. **Refresh token rotation**: Implement automatic refresh token requests
3. **Multi-account support**: Allow users to connect multiple Gmail accounts
4. **Sync history**: Track sync times and status
5. **Webhook updates**: Real-time email updates via Gmail push notifications
6. **Rate limiting**: Implement rate limiting on sync endpoint
7. **Advanced filters**: Allow users to sync only certain labels/folders
