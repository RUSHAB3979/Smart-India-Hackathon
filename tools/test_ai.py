from ai_service import is_ai_service_available, get_ai_service

print("Testing improved AI service connection...")
try:
    # Test availability
    available = is_ai_service_available()
    print(f"AI Service Available: {available}")
    
    if available:
        # Test actual sentiment analysis with various types of comments
        service = get_ai_service()
        
        test_comments = [
            "This policy is excellent and will benefit all companies",
            "This is terrible and should be removed",
            "I suggest adding a responsive UI feature", 
            "How does this work exactly?",
            "Test comment"  # The problematic case
        ]
        
        for comment in test_comments:
            result = service.analyze_sentiment(comment)
            print(f"Comment: '{comment}' → {result}")
    else:
        print("AI service not available, will use fallback")
        
except Exception as e:
    print(f"Error testing AI service: {e}")