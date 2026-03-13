# Gmail Integration & Structured Data Extraction Setup

## Overview

This system automatically extracts and structures data from your Gmail inbox by:
1. **Syncing emails** from your Gmail account
2. **Extracting keywords** (internship, job, workshop, webinar, event)
3. **Finding deadlines** from email content
4. **Storing structured data** in MongoDB
5. **Displaying dashboards** with charts and category filtering

## Setup Instructions

### Step 1: Create Gmail Service Account & Credentials

Since you already have `gmail_credentials.json`, verify it has the correct structure:

```json
{
  "type": "service_account",
  "project_id": "your-project-id",
  "private_key_id": "your-key-id",
  "private_key": "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n",
  "client_email": "your-email@project.iam.gserviceaccount.com",
  "client_id": "your-client-id",
  "auth_uri": "https://accounts.google.com/o/oauth2/auth",
  "token_uri": "https://oauth2.googleapis.com/token",
  "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
  "client_x509_cert_url": "your-cert-url"
}
```

#### If you need to create it:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or use existing)
3. Enable Gmail API:
   - Go to **APIs & Services** > **Library**
   - Search "Gmail API"
   - Click **Enable**
4. Create Service Account:
   - Go to **APIs & Services** > **Credentials**
   - Click **Create Credentials** > **Service Account**
   - Fill in the details and create
5. Create Key:
   - Click the service account
   - Go to **Keys** tab
   - Click **Add Key** > **Create new key** > **JSON**
   - Save as `gmail_credentials.json` in `backend/` folder
6. Share your Gmail account with the service account email:
   - Open Gmail
   - Go to **Settings** > **Forwarding & POP/IMAP**
   - Note your Gmail address for next step
7. Grant the service account access (optional - service account can monitor own inbox):
   - In Google Cloud Console, add the main Gmail account as a User with the Service Account

### Step 2: Verify Backend Configuration

The `.env` file should have:

```env
MONGODB_URI=mongodb+srv://bunny_db_user:Bunny%40123@remindme.ys5ngzj.mongodb.net/aadhrita
GMAIL_CREDENTIALS_PATH=./gmail_credentials.json
```

### Step 3: Restart Backend

```bash
cd backend
python app.py
```

The server should start without errors. Check for:
- ✅ Flask server running on http://localhost:5000
- ✅ MongoDB connection successful
- ✅ Gmail service initialized (will test on first sync)

### Step 4: Update Frontend Messages Page

The `messages.html` page is already configured with:
- ✅ Gmail sync button
- ✅ Category filtering (internship, job, workshop, webinar, event)
- ✅ Dashboard charts
- ✅ Deadline extraction display
- ✅ Email detail modal

## Features

### 1. Email Synchronization
**Endpoint**: `POST /gmail/sync`

Fetches emails from Gmail and extracts:
- Subject and sender
- **Keywords** (internship, job, workshop, webinar, event)
- **Deadlines** (dates found in email body)
- **OTPs & Codes** (for security alerts)

**Frontend**: Click "Sync Gmail" button to import emails

### 2. Category Detection

Automatically categorizes emails based on keywords:

| Category | Keywords |
|----------|----------|
| 🎓 Internship | internship, intern |
| 💼 Job | job, position, hiring, recruitment, apply now |
| 🛠️ Workshop | workshop, training, course |
| 🎥 Webinar | webinar, seminar, online event |
| 📅 Event | event, conference, meetup, summit |

### 3. Deadline Extraction

Extracts deadline information using patterns:
- "deadline: 15-03-2026"
- "due: March 15"
- "by: 15/03/2026"
- "application closing: April 1"
- Direct dates (1-31 / 1-12 / 2024-2099)

### 4. Structured Data Storage

**Collections in MongoDB**:

```javascript
emails collection
{
  _id: ObjectId(...),
  uid: "user-uuid",
  message_id: "gmail-message-id",
  subject: "Internship Opportunity...",
  sender: "recruitment@company.com",
  body: "First 500 chars of email...",
  category: "internship",
  deadlines: ["15-03-2026", "March 15"],
  keywords_found: {
    "internship": "internship"
  },
  extracted_codes: { ... },
  created_at: ISODate(...),
  updated_at: ISODate(...)
}
```

### 5. Dashboard & Charts

**Displays**:
- Total emails synced
- Emails with deadlines
- Number of categories found
- Doughnut chart of category distribution
- List of emails with category tags
- Deadlines highlighted in red

### 6. Email Detail View

Click any email to see:
- Full subject
- Sender email
- Category badge
- All extracted deadlines
- First 500 chars of body

## API Endpoints

### Sync Emails
```bash
POST /gmail/sync
Authorization: Bearer {uid}
Body: { "max_results": 20 }

Response: {
  "message": "Emails synced successfully",
  "count": 15,
  "processed": [...]
}
```

### Get Emails (Filtered)
```bash
GET /gmail/emails?category=internship&limit=50
Authorization: Bearer {uid}

Response: {
  "count": 5,
  "emails": [...]
}
```

### Get Email Detail
```bash
GET /gmail/email/{email_id}
Authorization: Bearer {uid}

Response: {
  "id": "...",
  "subject": "...",
  "category": "internship",
  "deadlines": ["..."],
  "body": "...",
  ...
}
```

### Get Dashboard Stats
```bash
GET /gmail/dashboard
Authorization: Bearer {uid}

Response: {
  "statistics": {
    "categories": ["internship", "job"],
    "counts": [5, 3],
    "total": 8
  },
  "upcoming_deadlines": [...],
  "total_emails": 15
}
```

## Testing the Integration

### Test 1: Sync Emails
1. Go to **Messages** page
2. Click **"Sync Gmail"** button
3. Should see toast message: "✅ Synced X emails from Gmail!"
4. Emails appear in list with category emojis

### Test 2: Category Filtering
1. Click category buttons (🎓 Internship, 💼 Job, etc.)
2. Email list updates to show only that category
3. Chart updates

### Test 3: Email Details
1. Click any email in the list
2. Modal opens showing:
   - Subject
   - Sender
   - Category
   - Deadlines (if found)
   - Email body

### Test 4: MongoDB Verification
```javascript
// In MongoDB shell/compass
use aadhrita
db.emails.find({}).pretty()

// Filter by category
db.emails.find({"category": "internship"}).pretty()

// Find emails with deadlines
db.emails.find({"deadlines": {$ne: []}}).pretty()
```

## Troubleshooting

### "Cannot read property of undefined" Gmail Error
**Problem**: Gmail credentials file not found or invalid
**Solution**:
1. Verify `gmail_credentials.json` exists in `backend/` folder
2. Check `GMAIL_CREDENTIALS_PATH=./gmail_credentials.json` in `.env`
3. Restart backend: `python app.py`

### "No emails synced" or Empty List
**Problem**: Service account may not have email access
**Solution**:
1. Ensure service account JSON is valid
2. For personal Gmail: Either grant access to service account or use OAuth2 authentication
3. Check Gmail API is enabled in Google Cloud Console
4. For testing: Ensure Gmail account has emails in inbox

### "Deadlines not extracting"
**Problem**: Email format doesn't match patterns
**Solution**:
1. Patterns look for specific keywords: "deadline:", "due:", "by:", "until:", "closing:"
2. Add more pattern examples in `gmail_service.py` `DEADLINE_PATTERNS`
3. Dates should be in format: DD-MM-YYYY, DD/MM/YYYY, or Month DD, YYYY

### "Categories not detected"
**Problem**: Keywords not found in email
**Solution**:
1. Categories are case-insensitive
2. Searches in both subject and body
3. Add more keywords in `gmail_service.py` `KEYWORDS` dict
4. Example: Add "cointernsip" under internship if typos are common

### Chart not displaying
**Problem**: Chart.js not loaded or no data
**Solution**:
1. Check Chart.js CDN is accessible
2. Ensure at least one email is synced
3. Check browser console (F12) for JS errors
4. Verify dashboard endpoint returns data: `GET /gmail/dashboard`

## Customization

### Add More Keywords

Edit `backend/gmail_service.py`:

```python
KEYWORDS = {
    'internship': ['internship', 'intern', 'placement'],  # Add 'placement'
    'job': ['job', 'position', 'hiring', 'recruitment', 'apply now', 'vacancy'],  # Add 'vacancy'
    # ... more categories
}
```

### Add More Deadline Patterns

```python
DEADLINE_PATTERNS = [
    r'deadline[:\s]+([^,\n]+)',
    r'due[:\s]+([^,\n]+)',
    r'by[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
    r'until[:\s]+([^,\n]+)',
    r'closing[:\s]+([^,\n]+)',
    r'submit by[:\s]+([^,\n]+)',  # Add custom pattern
    r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
]
```

### Customize Colors

In `messages.html`, update `categoryColors`:

```javascript
const categoryColors = {
    'internship': '#3b82f6',   // Blue
    'job': '#10b981',          // Green
    'workshop': '#a855f7',     // Purple
    'webinar': '#f59e0b',      // Amber
    'event': '#ef4444'         // Red
    // Add more categories here
};
```

## Performance Tips

1. **Limit sync results**: Set `max_results` in Sync button (default: 20)
   - Smaller = faster sync
   - Use 50-100 for weekly syncs

2. **Indexes in MongoDB**: Create indexes for faster queries
   ```javascript
   db.emails.createIndex({ "uid": 1 })
   db.emails.createIndex({ "category": 1 })
   db.emails.createIndex({ "deadlines": 1 })
   ```

3. **Archive old emails**: Periodically delete old synced emails
   ```javascript
   db.emails.deleteMany({ "created_at": { $lt: new Date(Date.now() - 90*24*60*60*1000) } })
   ```

## Future Enhancements

Potential features to add:
- [ ] Gmail OAuth2 authentication (instead of service account)
- [ ] Smart deadline reminders (notifications before deadline)
- [ ] Email reply tracking
- [ ] PDF extraction from attachments
- [ ] NLP sentiment analysis
- [ ] AI-powered response suggestions
- [ ] Integration with Google Calendar
- [ ] Slack/Teams notifications

## Data Privacy

⚠️ **Important**: 
- Service account has access to emails synced
- Ensure `gmail_credentials.json` is in `.gitignore`
- Store sensitive keys in environment variables only
- Never commit credentials to version control

## Support

For issues:
1. Check logs: Run `python app.py` and look for errors
2. Check MongoDB: Verify `db.emails.find()` returns expected structure
3. Check API: Test with `curl http://localhost:5000/gmail/dashboard` (with auth header)
4. Check frontend: Open browser console (F12) for JavaScript errors
