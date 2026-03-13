from models import Email
import os
os.chdir('d:\\aadhrita\\backend')

# Check what emails are in the database
emails = Email.find_by_uid('test_user', limit=10)
print(f"Found {len(emails)} emails for test_user")

for i, email in enumerate(emails):
    print(f"\nEmail {i+1}:")
    print(f"  Subject: {email.get('subject', 'No subject')}")
    print(f"  Deadlines: {email.get('deadlines', [])}")
    print(f"  Category: {email.get('category')}")
    print(f"  Keywords: {email.get('keywords_found', {})}")
    print(f"  Created: {email.get('created_at')}")