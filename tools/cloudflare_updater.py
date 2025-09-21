#!/usr/bin/env python3
"""
Cloudflare URL Updater for Flask App
Simple script to update your Flask app with the Cloudflare tunnel URL
"""

import os
import re

def update_flask_app_url(cloudflare_url):
    """Update the Flask app with Cloudflare tunnel URL"""
    
    if not cloudflare_url:
        print("❌ No URL provided!")
        return False
    
    # Ensure proper URL format
    if not cloudflare_url.startswith(('http://', 'https://')):
        cloudflare_url = 'https://' + cloudflare_url
    
    # Add /api/generate to the end if not present
    if not cloudflare_url.endswith('/api/generate'):
        if cloudflare_url.endswith('/'):
            cloudflare_url += 'api/generate'
        else:
            cloudflare_url += '/api/generate'
    
    print(f"🎯 Full API URL: {cloudflare_url}")
    
    # Update feedback/app.py
    feedback_app_path = "feedback/app.py"
    
    if not os.path.exists(feedback_app_path):
        print(f"❌ File not found: {feedback_app_path}")
        return False
    
    try:
        # Read the file
        with open(feedback_app_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Replace the OLLAMA_API_URL line
        pattern = r'OLLAMA_API_URL = "[^"]*"'
        new_line = f'OLLAMA_API_URL = "{cloudflare_url}"'
        
        if re.search(pattern, content):
            updated_content = re.sub(pattern, new_line, content)
            
            # Write back to file
            with open(feedback_app_path, 'w', encoding='utf-8') as f:
                f.write(updated_content)
            
            print(f"✅ Updated {feedback_app_path}")
            return True
        else:
            print(f"⚠️  Could not find OLLAMA_API_URL pattern in {feedback_app_path}")
            return False
            
    except Exception as e:
        print(f"❌ Error updating {feedback_app_path}: {e}")
        return False

def test_connection(api_url):
    """Quick test of the API URL"""
    try:
        import requests
        
        print(f"🧪 Testing connection to: {api_url}")
        
        # Simple health check
        base_url = api_url.replace('/api/generate', '')
        response = requests.get(base_url, timeout=10)
        
        if response.status_code == 200:
            print("✅ Cloudflare tunnel is accessible!")
            return True
        else:
            print(f"⚠️  Tunnel returned status code: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"⚠️  Could not test connection: {e}")
        return False

def main():
    print("🌐 Cloudflare URL Updater for Flask App")
    print("=" * 50)
    
    print("📋 Paste your Cloudflare tunnel URL here.")
    print("   It should look like: https://random-words-123.trycloudflare.com")
    print()
    
    cloudflare_url = input("🌐 Enter your Cloudflare tunnel URL: ").strip()
    
    if not cloudflare_url:
        print("❌ No URL provided. Exiting.")
        return
    
    if 'trycloudflare.com' not in cloudflare_url:
        print("⚠️  This doesn't look like a Cloudflare tunnel URL.")
        confirm = input("Continue anyway? (y/N): ").strip().lower()
        if confirm != 'y':
            return
    
    # Update the Flask app
    success = update_flask_app_url(cloudflare_url)
    
    if success:
        # Test the connection
        api_url = cloudflare_url if cloudflare_url.endswith('/api/generate') else cloudflare_url + '/api/generate'
        test_connection(api_url)
        
        print(f"\n🎉 Update complete!")
        print(f"🔗 Your API URL: {api_url}")
        print(f"\n✅ Next steps:")
        print("1. Start your Flask app: python feedback/app.py")
        print("2. Test your sentiment analysis!")
        print("3. Visit http://localhost:5000 to try it out")
    else:
        print("\n❌ Update failed. Please check the error messages above.")

if __name__ == "__main__":
    main()