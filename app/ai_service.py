"""
AI Service Integration for MCA eConsultation Platform
Integrates with Ollama LLM for advanced sentiment analysis and text processing
"""

import requests
import json
import pandas as pd
from typing import Dict, List, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AISentimentService:
    """AI-powered sentiment analysis service using Ollama LLM"""
    
    def __init__(self, ollama_url: str = "https://retrieval-craig-collective-saints.trycloudflare.com/api/generate"):
        self.ollama_url = ollama_url
        self.model = "llama3"
    
    def analyze_sentiment(self, comment: str) -> Dict[str, float]:
        """
        Analyze sentiment of a single comment using AI
        Returns confidence scores for each sentiment category
        """
        prompt = f"""
        <|begin_of_text|><|start_header_id|>system<|end_header_id|>
        You are an expert assistant analyzing stakeholder feedback for India's Ministry of Corporate Affairs. Your task is to classify user comments into EXACTLY one of these four categories: Supportive, Opposed, Suggesting an amendment, or Asking a question. 

        CRITICAL INSTRUCTIONS:
        - Respond with ONLY the exact category name
        - For test comments or unclear input, choose the most appropriate category
        - Pay attention to sarcastic comments where literal meaning is inverted
        
        CLASSIFICATION RULES:
        - Supportive: Positive feedback, praise, agreement, thanks, appreciation
        - Opposed: Negative feedback, criticism, disagreement, complaints  
        - Suggesting an amendment: Constructive suggestions, improvements, modifications
        - Asking a question: Questions, requests for clarification, inquiries

        EXAMPLES:
        "I fully support the proposed changes" → Supportive
        "This policy is terrible and should be removed" → Opposed  
        "I suggest extending the timeline from 60 to 90 days" → Suggesting an amendment
        "Could you clarify if this applies to subsidiaries?" → Asking a question
        "Wow, another brilliant policy that will have no real impact" → Opposed
        "Great policy! Thanks to govt" → Supportive
        "This is so awful" → Opposed
        "How to use this?" → Asking a question
        "It is good but some changes are necessary" → Suggesting an amendment

        <|eot_id|><|start_header_id|>user<|end_header_id|>
        Classify this comment: "{comment}"
        
        Classification:<|eot_id|><|start_header_id|>assistant<|end_header_id|>
        """

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }

        try:
            response = requests.post(self.ollama_url, json=payload, timeout=30)
            response.raise_for_status()
            
            response_text = response.text
            data = json.loads(response_text)
            classification = data.get('response', '').strip()

            labels = ["Supportive", "Opposed", "Suggesting an amendment", "Asking a question"]
            confidences = {label: 0.0 for label in labels}
            
            # Check for exact matches first
            for label in labels:
                if label.lower() in classification.lower():
                    confidences[label] = 1.0
                    return confidences
            
            # Enhanced keyword-based classification with more comprehensive patterns
            comment_lower = comment.lower()
            classification_lower = classification.lower()
            
            # Supportive patterns
            supportive_words = ['support', 'good', 'excellent', 'amazing', 'wonderful', 'great', 'best', 
                               'helpful', 'fantastic', 'awesome', 'brilliant', 'perfect', 'outstanding',
                               'appreciate', 'thank', 'grateful', 'pleased', 'satisfied', 'approve',
                               'favor', 'endorse', 'commend', 'praise', 'love', 'like']
            
            # Opposed patterns  
            opposed_words = ['oppose', 'bad', 'awful', 'worst', 'terrible', 'hate', 'dislike',
                            'horrible', 'disgusting', 'pathetic', 'useless', 'pointless', 'waste',
                            'stupid', 'ridiculous', 'nonsense', 'reject', 'against', 'disagree',
                            'unacceptable', 'disappointing', 'failed', 'failure', 'wrong']
            
            # Amendment patterns
            amendment_words = ['suggest', 'recommend', 'improve', 'change', 'modify', 'add', 'amendment',
                              'enhance', 'update', 'revise', 'adjust', 'better', 'should', 'could',
                              'might', 'perhaps', 'maybe', 'consider', 'proposal', 'alternative']
            
            # Question patterns
            question_words = ['question', 'ask', 'how', 'what', 'when', 'where', 'why', 'who',
                             'clarify', 'explain', 'help', 'understand', 'know', 'tell', 'show']
            
            # Check comment content for patterns
            if any(word in comment_lower for word in supportive_words):
                confidences["Supportive"] = 1.0
                return confidences
            elif any(word in comment_lower for word in opposed_words):
                confidences["Opposed"] = 1.0
                return confidences
            elif any(word in comment_lower for word in amendment_words) and ('but' in comment_lower or 'however' in comment_lower or 'suggest' in comment_lower):
                confidences["Suggesting an amendment"] = 1.0
                return confidences
            elif any(word in comment_lower for word in question_words) or '?' in comment:
                confidences["Asking a question"] = 1.0
                return confidences
            
            # Check AI response for patterns if comment analysis wasn't conclusive
            if any(word in classification_lower for word in supportive_words):
                confidences["Supportive"] = 1.0
                return confidences
            elif any(word in classification_lower for word in opposed_words):
                confidences["Opposed"] = 1.0
                return confidences
            elif any(word in classification_lower for word in amendment_words):
                confidences["Suggesting an amendment"] = 1.0
                return confidences
            elif any(word in classification_lower for word in question_words):
                confidences["Asking a question"] = 1.0
                return confidences
            
            # Handle edge cases based on comment length and content
            if len(comment.strip()) < 10:
                if any(neg in comment_lower for neg in ['bad', 'awful', 'worst', 'hate']):
                    confidences["Opposed"] = 1.0
                elif any(pos in comment_lower for pos in ['good', 'great', 'amazing', 'wow']):
                    confidences["Supportive"] = 1.0
                else:
                    confidences["Supportive"] = 0.5  # Default for very short comments
                return confidences
                
            logger.warning(f"Could not classify comment: {comment[:50]}... Response: {classification}")
            # Return a more intelligent default based on common patterns
            if 'neutral' in classification_lower or 'unclear' in classification_lower:
                confidences["Supportive"] = 0.5  # Default neutral classification
            else:
                confidences["Supportive"] = 0.5  # Default classification
            return confidences
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {e}")
            return {"Error": 1.0}
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            return {"Error": 1.0}
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return {"Error": 1.0}
    
    def generate_summary(self, comment: str) -> str:
        """
        Generate a concise summary of a comment using AI
        """
        prompt = f"""
        <|begin_of_text|><|start_header_id|>system<|end_header_id|>
        You are an expert assistant summarizing stakeholder feedback for India's Ministry of Corporate Affairs. Create a concise, professional summary of the stakeholder's comment that captures the key points and concerns. Keep it under 50 words and maintain the original intent.
        <|eot_id|><|start_header_id|>user<|end_header_id|>
        Summarize this stakeholder comment:
        "{comment}"
        <|eot_id|><|start_header_id|>assistant<|end_header_id|>
        Summary:
        """

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }

        try:
            response = requests.post(self.ollama_url, json=payload, timeout=30)
            response.raise_for_status()
            
            response_text = response.text
            data = json.loads(response_text)
            summary = data.get('response', '').strip()
            
            # Clean up the summary
            if summary.startswith("Summary:"):
                summary = summary[8:].strip()
            
            return summary if summary else "Unable to generate summary"
        except Exception as e:
            logger.error(f"Summary generation failed: {e}")
            return "Unable to generate summary"
    
    def analyze_batch_sentiments(self, comments: List[str]) -> List[Dict[str, float]]:
        """
        Analyze sentiments for multiple comments
        """
        results = []
        for comment in comments:
            result = self.analyze_sentiment(comment)
            results.append(result)
        return results
    
    def generate_insights(self, comments: List[str]) -> Dict[str, any]:
        """
        Generate overall insights from a collection of comments
        """
        if not comments:
            return {"error": "No comments provided"}
        
        # Analyze all comments
        sentiment_results = self.analyze_batch_sentiments(comments)
        
        # Calculate overall sentiment distribution
        sentiment_counts = {}
        for result in sentiment_results:
            for sentiment, confidence in result.items():
                if confidence > 0.5:  # Only count confident classifications
                    sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1
        
        # Generate overall summary
        combined_text = " ".join(comments[:10])  # Use first 10 comments for summary
        overall_summary = self.generate_summary(combined_text)
        
        return {
            "total_comments": len(comments),
            "sentiment_distribution": sentiment_counts,
            "overall_summary": overall_summary,
            "detailed_results": sentiment_results
        }

class FallbackSentimentService:
    """Fallback sentiment analysis using rule-based approach"""
    
    def analyze_sentiment(self, comment: str) -> Dict[str, float]:
        """Rule-based sentiment analysis as fallback"""
        comment_lower = comment.lower()
        
        # Supportive keywords
        supportive_words = ['support', 'agree', 'good', 'excellent', 'welcome', 'beneficial', 'positive', 'approve']
        # Opposed keywords  
        opposed_words = ['oppose', 'against', 'disagree', 'bad', 'terrible', 'awful', 'harmful', 'negative', 'reject', 'nuisance']
        # Amendment keywords
        amendment_words = ['suggest', 'propose', 'recommend', 'modify', 'change', 'amend', 'revise', 'improve']
        # Question keywords
        question_words = ['?', 'what', 'how', 'when', 'where', 'why', 'clarify', 'explain', 'understand']
        
        supportive_score = sum(1 for word in supportive_words if word in comment_lower)
        opposed_score = sum(1 for word in opposed_words if word in comment_lower)
        amendment_score = sum(1 for word in amendment_words if word in comment_lower)
        question_score = sum(1 for word in question_words if word in comment_lower)
        
        scores = {
            'Supportive': supportive_score,
            'Opposed': opposed_score,
            'Suggesting an amendment': amendment_score,
            'Asking a question': question_score
        }
        
        # Normalize scores
        total = sum(scores.values())
        if total > 0:
            return {k: v/total for k, v in scores.items()}
        else:
            return {'Supportive': 0.25, 'Opposed': 0.25, 'Suggesting an amendment': 0.25, 'Asking a question': 0.25}
    
    def generate_summary(self, comment: str) -> str:
        """Simple summary generation"""
        words = comment.split()
        if len(words) <= 20:
            return comment
        return " ".join(words[:20]) + "..."
    
    def analyze_batch_sentiments(self, comments: List[str]) -> List[Dict[str, float]]:
        """Analyze multiple comments using rule-based approach"""
        return [self.analyze_sentiment(comment) for comment in comments]
    
    def generate_insights(self, comments: List[str]) -> Dict[str, any]:
        """Generate insights using rule-based approach"""
        if not comments:
            return {"error": "No comments provided"}
        
        sentiment_results = self.analyze_batch_sentiments(comments)
        
        sentiment_counts = {}
        for result in sentiment_results:
            for sentiment, confidence in result.items():
                if confidence > 0.3:
                    sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1
        
        return {
            "total_comments": len(comments),
            "sentiment_distribution": sentiment_counts,
            "overall_summary": f"Analysis of {len(comments)} stakeholder comments",
            "detailed_results": sentiment_results
        }

# Global AI service instance
ai_service = None
fallback_service = FallbackSentimentService()

def get_ai_service() -> AISentimentService:
    """Get AI service instance, create if not exists"""
    global ai_service
    if ai_service is None:
        ai_service = AISentimentService("https://retrieval-craig-collective-saints.trycloudflare.com/api/generate")
    return ai_service

def is_ai_service_available() -> bool:
    """Check if AI service is available"""
    try:
        service = get_ai_service()
        # Test with a simple comment
        result = service.analyze_sentiment("Test comment")
        return "Error" not in result
    except Exception:
        return False

def get_sentiment_service():
    """Get available sentiment service (AI or fallback)"""
    if is_ai_service_available():
        return get_ai_service()
    else:
        logger.warning("AI service not available, using fallback service")
        return fallback_service
