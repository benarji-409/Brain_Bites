import re
from datetime import datetime

# Test deadline extraction patterns
DEADLINE_PATTERNS = [
    r'deadline[:\s]+([^,\n]+)',
    r'due[:\s]+([^,\n]+)',
    r'by[:\s]+([^,\n]+)',
    r'until[:\s]+([^,\n]+)',
    r'closing[:\s]+([^,\n]+)',
    r'submit[:\s]+by[:\s]+([^,\n]+)',
    r'application[:\s]+deadline[:\s]+([^,\n]+)',
    r'registration[:\s]+deadline[:\s]+([^,\n]+)',
    r'apply[:\s]+by[:\s]+([^,\n]+)',
    r'last[:\s]+date[:\s]+([^,\n]+)',
    r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',  # Date pattern
    r'(\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{2,4})',  # Month name dates
    r'(\d{4}-\d{2}-\d{2})',  # ISO date format
]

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

# Test with sample texts
test_texts = [
    "Please submit your application by March 15, 2024. The deadline is approaching.",
    "Register for the Python workshop. Registration deadline: 2024-03-20",
    "Great internship opportunity. Submit applications by April 1, 2024.",
    "Workshop registration closing on 15/03/2024",
    "Apply by May 10th for the summer internship program"
]

for text in test_texts:
    deadlines = extract_deadlines(text)
    print(f"Text: {text}")
    print(f"Deadlines found: {deadlines}")
    print("---")