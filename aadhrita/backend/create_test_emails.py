from models import Email
import os
from datetime import datetime

os.chdir('d:\\aadhrita\\backend')

# Create test emails with deadlines
test_emails = [
    {
        'subject': 'Job Application Deadline - Software Engineer',
        'sender': 'hr@techcompany.com',
        'body': 'Please submit your application by March 15, 2024. The deadline is approaching.',
        'deadlines': ['March 15, 2024', '15/03/2024']
    },
    {
        'subject': 'Workshop Registration Closing Soon',
        'sender': 'events@university.edu',
        'body': 'Register for the Python workshop. Registration deadline: 2024-03-20',
        'deadlines': ['2024-03-20']
    },
    {
        'subject': 'Internship Opportunity - Apply by April 1st',
        'sender': 'careers@startup.com',
        'body': 'Great internship opportunity. Submit applications by April 1, 2024.',
        'deadlines': ['April 1, 2024']
    }
]

for i, email_data in enumerate(test_emails):
    try:
        email_id = Email.create(
            uid='test_user',
            message_id=f'test_message_{i}',
            subject=email_data['subject'],
            sender=email_data['sender'],
            body=email_data['body'],
            category='job' if 'job' in email_data['subject'].lower() else 'workshop',
            deadlines=email_data['deadlines']
        )
        print(f"Created test email: {email_data['subject']}")
    except Exception as e:
        print(f"Error creating email {i}: {e}")