from app import calculate_sentiment_stats, read_feedbacks

feedbacks = read_feedbacks()
print(f"Total feedbacks: {len(feedbacks)}")

# Print first few feedbacks to check content
for i, f in enumerate(feedbacks[:5]):
    print(f"Feedback {i+1}: {f.get('sentiment')} - {f.get('comment_text')[:50]}")

stats = calculate_sentiment_stats(feedbacks)
print(f"\nSentiment Stats: {stats}")

# Count sentiments manually for verification
sentiments = [f.get("sentiment", "Neutral") for f in feedbacks]
from collections import Counter
counts = Counter(sentiments)
print(f"\nManual count: {dict(counts)}")