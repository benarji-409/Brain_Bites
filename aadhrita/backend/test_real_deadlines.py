import re

# Test the current deadline extraction logic
def extract_deadlines(text):
    combined_text = text.lower()
    deadlines = []

    # First, try to find specific date patterns
    date_patterns = [
        r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',  # Date pattern like 15/03/2024
        r'(\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{2,4})',  # Month name dates like March 15, 2024
        r'(\d{4}-\d{2}-\d{2})',  # ISO date format like 2024-03-20
    ]

    for pattern in date_patterns:
        matches = re.findall(pattern, combined_text, re.IGNORECASE)
        if matches:
            deadlines.extend(matches)

    # Then try contextual patterns that should be followed by dates
    context_patterns = [
        r'deadline[:\s]+([a-z0-9\s/-]+)',
        r'due[:\s]+(?:date[:\s]+)?([a-z0-9\s/-]+)',
        r'by[:\s]+([a-z0-9\s/-]+)',
        r'until[:\s]+([a-z0-9\s/-]+)',
        r'closing[:\s]+(?:date[:\s]+)?([a-z0-9\s/-]+)',
        r'submit[:\s]+by[:\s]+([a-z0-9\s/-]+)',
        r'application[:\s]+deadline[:\s]+([a-z0-9\s/-]+)',
        r'registration[:\s]+deadline[:\s]+([a-z0-9\s/-]+)',
        r'apply[:\s]+by[:\s]+([a-z0-9\s/-]+)',
        r'last[:\s]+date[:\s]+([a-z0-9\s/-]+)',
    ]

    for pattern in context_patterns:
        matches = re.findall(pattern, combined_text, re.IGNORECASE)
        if matches:
            # Filter matches to only include those that look like dates
            for match in matches:
                cleaned = match.strip()
                # Check if it contains date-like patterns
                if (re.search(r'\d{1,2}[/-]\d{1,2}', cleaned) or
                    re.search(r'\d{4}-\d{2}-\d{2}', cleaned) or
                    re.search(r'(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{1,2}', cleaned, re.IGNORECASE) or
                    re.search(r'\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)', cleaned, re.IGNORECASE)):
                    if len(cleaned) <= 20:  # Reasonable length limit
                        deadlines.append(cleaned)

    # Remove duplicates and clean up
    unique_deadlines = list(set(deadlines))
    # Sort by length (shorter, more specific dates first)
    unique_deadlines.sort(key=len)

    return unique_deadlines[:3]

# Test with real email content that might be in the user's inbox
test_emails = [
    "Subject: Summer Internship Application Deadline\n\nDear Student,\n\nThe application deadline for our Summer 2024 Internship Program is March 15, 2024. Please submit your application by this date.",
    "Subject: Workshop Registration\n\nRegister for the Python Data Science Workshop. Registration closes on 2024-04-10. Don't miss out!",
    "Subject: Job Opportunity\n\nWe have an exciting job opening. Applications are due by May 20, 2024. Apply now!",
    "Subject: Event Reminder\n\nThe annual tech conference is happening soon. Early bird registration ends 15/03/2024.",
    "Subject: Scholarship Application\n\nThe deadline for scholarship applications is April 30, 2024. Submit your materials before this date."
]

for email in test_emails:
    subject_line = email.split('Subject:')[1].split('\n')[0].strip()
    print(f"Email: {subject_line}")
    deadlines = extract_deadlines(email)
    print(f"Extracted deadlines: {deadlines}")
    print("---")