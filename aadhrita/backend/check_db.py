import os
os.chdir('d:\\aadhrita\\backend')
from models import Email

# Check all emails in the database
emails = list(Email.find_by_uid('test_user', limit=50))
print(f'Total emails found: {len(emails)}')

for i, email in enumerate(emails[:5]):  # Show first 5
    print(f'\nEmail {i+1}:')
    print(f'  Subject: {email.get("subject", "No subject")}')
    print(f'  Deadlines: {email.get("deadlines", [])}')
    print(f'  Category: {email.get("category")}')
    print(f'  Body preview: {email.get("body", "")[:100]}...')

# Also check if there are any emails with deadlines at all
all_emails = list(Email.find_by_uid('test_user', limit=100))
emails_with_deadlines = [e for e in all_emails if e.get('deadlines') and len(e.get('deadlines', [])) > 0]
print(f'\nEmails with deadlines: {len(emails_with_deadlines)}')

if emails_with_deadlines:
    print('\nSample email with deadline:')
    email = emails_with_deadlines[0]
    print(f'  Subject: {email.get("subject")}')
    print(f'  Deadlines: {email.get("deadlines")}')
    print(f'  Full body: {email.get("body")[:200]}...')