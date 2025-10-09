import sys
import os

# Add project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.ai_service import get_sentiment_service

print("Testing improved AI classification...")
service = get_sentiment_service()

# Test the problematic comments from the screenshot
test_comments = [
    "bad",                                                    # Should be Opposed
    "this is so awfull",                                     # Should be Opposed  
    "This is the worst rules and regulations you can ever add", # Should be Opposed
    "Bad services i didnt liked this",                       # Should be Opposed
    "wow another policy of no use",                          # Should be Opposed
    "Thanks",                                                # Should be Supportive or Asking question
    "wow",                                                   # Context dependent
    "it is good but some changes are necessary like adding a responsive UI", # Should be Suggesting amendment
    "is this really working?",                               # Should be Asking question
    "Hey everything looks cool but how to use this?"         # Should be Asking question
]

for comment in test_comments:
    result = service.analyze_sentiment(comment)
    # Find the classification with highest confidence
    classification = max(result, key=result.get)
    confidence = result[classification]
    print(f"'{comment}' → {classification} ({confidence})")