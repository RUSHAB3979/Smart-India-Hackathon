#!/usr/bin/env python3
"""
Ngrok Connection Tester for AI Model
This script helps diagnose ngrok connection issues with your Google Colab hosted AI model.
"""

import requests
import json
import time

# Test URLs from your project
NGROK_URLS = [
    "https://330f6a0c7443.ngrok-free.app/api/generate",  # from feedback/app.py
    "https://b41cad064eee.ngrok-free.app/api/generate",  # from mca-sentiment-analysis/src/app.py
]

def get_urls_from_files():
    """Extract ngrok URLs from actual project files"""
    urls = []
    files_to_check = ["feedback/app.py", "mca-sentiment-analysis/src/app.py"]
    
    for file_path in files_to_check:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                import re
                matches = re.findall(r'OLLAMA_API_URL = "([^"]*ngrok[^"]*)"', content)
                urls.extend(matches)
        except:
            pass
    
    return list(set(urls))  # Remove duplicates

def test_ngrok_url(url):
    """Test a single ngrok URL with various request formats"""
    print(f"\n🔍 Testing URL: {url}")
    print("=" * 60)
    
    # Test 1: Basic connectivity check
    print("1️⃣ Testing basic connectivity...")
    try:
        response = requests.get(url.replace('/api/generate', ''), timeout=10)
        print(f"   ✅ Base URL accessible: {response.status_code}")
    except requests.exceptions.Timeout:
        print("   ❌ Connection timeout - ngrok tunnel may be down")
        return False
    except requests.exceptions.ConnectionError:
        print("   ❌ Connection error - URL may be invalid or tunnel closed")
        return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False
    
    # Test 2: Check if it's an ngrok browser warning
    print("2️⃣ Testing with ngrok-skip-browser-warning header...")
    headers = {"ngrok-skip-browser-warning": "true"}
    try:
        response = requests.get(url.replace('/api/generate', ''), headers=headers, timeout=10)
        print(f"   ✅ With ngrok header: {response.status_code}")
        if "ngrok" in response.text.lower() and "only tunnel" in response.text.lower():
            print("   ⚠️  This looks like an ngrok browser warning page")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 3: Try the actual API endpoint
    print("3️⃣ Testing API endpoint...")
    test_payload = {
        "model": "llama3",
        "prompt": "Hello, this is a test",
        "stream": False
    }
    
    headers = {
        "ngrok-skip-browser-warning": "true",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.post(url, json=test_payload, headers=headers, timeout=30)
        print(f"   Status Code: {response.status_code}")
        print(f"   Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"   ✅ API Response received: {data.get('response', 'No response field')[:100]}...")
                return True
            except json.JSONDecodeError:
                print(f"   ⚠️  Got response but not valid JSON: {response.text[:200]}...")
        else:
            print(f"   ❌ API Error: {response.text[:200]}...")
            
    except requests.exceptions.Timeout:
        print("   ❌ API request timeout - model might be loading or processing")
    except Exception as e:
        print(f"   ❌ API Error: {e}")
    
    return False

def main():
    print("🤖 Ngrok AI Model Connection Tester")
    print("=" * 60)
    print("This script will test your ngrok connections to help diagnose issues.\n")
    
    # Get URLs from actual files + hardcoded fallbacks
    dynamic_urls = get_urls_from_files()
    all_urls = list(set(NGROK_URLS + dynamic_urls))  # Combine and remove duplicates
    
    if dynamic_urls:
        print(f"📂 Found {len(dynamic_urls)} URL(s) in project files:")
        for url in dynamic_urls:
            print(f"   - {url}")
        print()
    
    working_urls = []
    
    for url in all_urls:
        if test_ngrok_url(url):
            working_urls.append(url)
    
    print("\n" + "=" * 60)
    print("📊 SUMMARY:")
    print("=" * 60)
    
    if working_urls:
        print(f"✅ Working URLs ({len(working_urls)}):")
        for url in working_urls:
            print(f"   - {url}")
    else:
        print("❌ No working URLs found!")
        print("\n🔧 TROUBLESHOOTING STEPS:")
        print("1. Check if your Google Colab notebook is still running")
        print("2. Verify ngrok tunnel is active in Colab")
        print("3. Get a fresh ngrok URL from your Colab output")
        print("4. Run 'python update_ngrok_url.py' to update all files")
        print("5. Make sure Ollama is running on port 11434 in Colab")
        print("6. Check if the model 'llama3' is loaded in Ollama")
    
    if len(working_urls) != len(all_urls):
        print(f"\n⚠️  Some URLs are not working. Update your code with working URLs:")
        for url in working_urls:
            print(f"   OLLAMA_API_URL = \"{url}\"")
        
        if not working_urls:
            print(f"\n💡 TIP: Use 'python update_ngrok_url.py' to easily update all files!")

if __name__ == "__main__":
    main()