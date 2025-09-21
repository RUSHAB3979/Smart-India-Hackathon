"""
Configuration file for Smart India Hackathon - MCA eConsultation Platform
"""

import os
from typing import Optional

class Config:
    """Main configuration class"""
    
    # Flask Configuration
    SECRET_KEY = "shubham_secret"
    DEBUG = True
    
    # File Paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    CSV_FILE = os.path.join(BASE_DIR, "feedback.csv")
    
    # Admin Credentials
    ADMIN_USERNAME = "admin"
    ADMIN_PASSWORD = "admin123"
    
    # Regular User Credentials
    USER_USERNAME = "Shubham"
    USER_PASSWORD = "0604"
    
    # AI Service Configuration
    AI_SERVICE_URL = "https://retrieval-craig-collective-saints.trycloudflare.com/api/generate"
    AI_MODEL = "llama3"
    AI_TIMEOUT = 30
    
    # CSV Headers
    CSV_HEADERS = [
        "comment_id", "act_title", "comment_text",
        "stakeholder_name", "stakeholder_category",
        "submission_date", "sentiment", "summary"
    ]
    
    @classmethod
    def get_ai_url(cls) -> str:
        """Get AI service URL from environment or config"""
        return os.getenv("AI_SERVICE_URL", cls.AI_SERVICE_URL)
    
    @classmethod
    def update_ai_url(cls, new_url: str) -> None:
        """Update AI service URL"""
        cls.AI_SERVICE_URL = new_url
        os.environ["AI_SERVICE_URL"] = new_url

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    
class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SECRET_KEY = os.getenv("SECRET_KEY", "your-super-secret-production-key")

# Default configuration
config = DevelopmentConfig()

# Easy API URL update function
def update_api_url(new_url: str) -> str:
    """
    Update the AI API URL across the application
    
    Args:
        new_url (str): New API endpoint URL
        
    Returns:
        str: Confirmation message
    """
    Config.update_ai_url(new_url)
    
    # Also update the ai_service.py file
    try:
        with open("ai_service.py", "r", encoding="utf-8") as f:
            content = f.read()
        
        # Replace the URL in the constructor
        old_pattern = 'ollama_url: str = "'
        start_idx = content.find(old_pattern)
        if start_idx != -1:
            start_idx += len(old_pattern)
            end_idx = content.find('"', start_idx)
            if end_idx != -1:
                new_content = content[:start_idx] + new_url + content[end_idx:]
                
                with open("ai_service.py", "w", encoding="utf-8") as f:
                    f.write(new_content)
                
                return f"✅ API URL updated successfully to: {new_url}"
        
        return "⚠️ Could not find URL pattern in ai_service.py"
        
    except Exception as e:
        return f"❌ Error updating API URL: {str(e)}"

if __name__ == "__main__":
    print("🔧 Configuration loaded")
    print(f"📡 Current AI URL: {config.get_ai_url()}")
    print(f"📁 CSV File: {config.CSV_FILE}")
    print(f"🔑 Debug Mode: {config.DEBUG}")