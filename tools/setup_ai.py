#!/usr/bin/env python3
"""
AI Service Setup Script for MCA eConsultation Platform
This script helps set up the AI integration with Ollama
"""

import subprocess
import sys
import requests
import json
import time

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def install_requirements():
    """Install required packages"""
    print("📦 Installing AI service requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements_ai.txt"])
        print("✅ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install requirements: {e}")
        return False

def check_ollama_installation():
    """Check if Ollama is installed and running"""
    print("🔍 Checking Ollama installation...")
    
    # Check if ollama command exists
    try:
        result = subprocess.run(["ollama", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Ollama installed: {result.stdout.strip()}")
        else:
            print("❌ Ollama not found. Please install Ollama from https://ollama.ai/")
            return False
    except FileNotFoundError:
        print("❌ Ollama not found. Please install Ollama from https://ollama.ai/")
        return False
    
    # Check if Ollama service is running
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            print("✅ Ollama service is running")
            return True
        else:
            print("❌ Ollama service is not responding")
            return False
    except requests.exceptions.RequestException:
        print("❌ Ollama service is not running. Please start it with: ollama serve")
        return False

def check_llama_model():
    """Check if Llama 3 model is available"""
    print("🤖 Checking for Llama 3 model...")
    
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=10)
        if response.status_code == 200:
            models = response.json().get("models", [])
            llama_models = [m for m in models if "llama3" in m.get("name", "").lower()]
            
            if llama_models:
                print(f"✅ Llama 3 model found: {llama_models[0]['name']}")
                return True
            else:
                print("❌ Llama 3 model not found")
                print("📥 Installing Llama 3 model...")
                try:
                    subprocess.run(["ollama", "pull", "llama3"], check=True)
                    print("✅ Llama 3 model installed successfully")
                    return True
                except subprocess.CalledProcessError:
                    print("❌ Failed to install Llama 3 model")
                    return False
        else:
            print("❌ Failed to check models")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Error checking models: {e}")
        return False

def test_ai_service():
    """Test the AI service integration"""
    print("🧪 Testing AI service integration...")
    
    try:
        # Import and test the AI service
        from ai_service import get_sentiment_service, is_ai_service_available
        
        if is_ai_service_available():
            print("✅ AI service is available and working")
            
            # Test sentiment analysis
            service = get_sentiment_service()
            test_comment = "I fully support this proposal. It's excellent!"
            result = service.analyze_sentiment(test_comment)
            
            if result and "Error" not in result:
                print(f"✅ Sentiment analysis test passed: {result}")
                return True
            else:
                print(f"❌ Sentiment analysis test failed: {result}")
                return False
        else:
            print("❌ AI service is not available")
            return False
            
    except ImportError as e:
        print(f"❌ Failed to import AI service: {e}")
        return False
    except Exception as e:
        print(f"❌ AI service test failed: {e}")
        return False

def create_startup_script():
    """Create a startup script for the AI service"""
    startup_script = """#!/bin/bash
# MCA eConsultation AI Service Startup Script

echo "🚀 Starting MCA eConsultation AI Service..."

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags > /dev/null; then
    echo "⚠️  Ollama is not running. Starting Ollama..."
    ollama serve &
    sleep 5
fi

# Start the Flask application
echo "🌐 Starting Flask application..."
python app.py
"""
    
    with open("start_ai_service.sh", "w") as f:
        f.write(startup_script)
    
    print("✅ Created startup script: start_ai_service.sh")

def main():
    """Main setup function"""
    print("🎯 MCA eConsultation AI Service Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Install requirements
    if not install_requirements():
        return False
    
    # Check Ollama installation
    if not check_ollama_installation():
        print("\n📋 To install Ollama:")
        print("1. Visit https://ollama.ai/")
        print("2. Download and install Ollama")
        print("3. Run: ollama serve")
        print("4. Run this setup script again")
        return False
    
    # Check Llama model
    if not check_llama_model():
        return False
    
    # Test AI service
    if not test_ai_service():
        print("\n⚠️  AI service test failed, but fallback service will work")
    
    # Create startup script
    create_startup_script()
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Start the Flask application: python app.py")
    print("2. Open http://localhost:5000 in your browser")
    print("3. Login as admin (admin/admin123) to access AI features")
    print("\n🔧 AI Service Status:")
    print("- AI service: Available (if Ollama is running)")
    print("- Fallback service: Always available")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
