#!/usr/bin/env python3
"""
Quick URL Updater for Ngrok
This script helps you quickly update the ngrok URL in all your project files.
"""

import os
import re

def update_ngrok_url_in_file(file_path, new_url):
    """Update the ngrok URL in a specific file"""
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return False
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Pattern to match ngrok URLs
        pattern = r'OLLAMA_API_URL = "[^"]*ngrok[^"]*"'
        new_line = f'OLLAMA_API_URL = "{new_url}"'
        
        if re.search(pattern, content):
            updated_content = re.sub(pattern, new_line, content)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(updated_content)
            print(f"✅ Updated {file_path}")
            return True
        else:
            print(f"⚠️  No ngrok URL pattern found in {file_path}")
            return False
            
    except Exception as e:
        print(f"❌ Error updating {file_path}: {e}")
        return False

def main():
    print("🔧 Ngrok URL Updater")
    print("=" * 50)
    
    # Get new URL from user
    print("📋 Copy the ngrok URL from your Google Colab output.")
    print("   It should look like: https://abc123def456.ngrok-free.app")
    print()
    
    new_base_url = input("🌐 Paste your new ngrok URL here: ").strip()
    
    if not new_base_url:
        print("❌ No URL provided. Exiting.")
        return
    
    # Ensure it's a proper ngrok URL
    if not new_base_url.startswith(('http://', 'https://')):
        new_base_url = 'https://' + new_base_url
    
    if not 'ngrok' in new_base_url:
        print("❌ This doesn't look like an ngrok URL.")
        return
    
    # Add /api/generate to the end if not present
    if not new_base_url.endswith('/api/generate'):
        if new_base_url.endswith('/'):
            new_base_url += 'api/generate'
        else:
            new_base_url += '/api/generate'
    
    print(f"\n🎯 Full API URL: {new_base_url}")
    
    # Files to update
    files_to_update = [
        "feedback/app.py",
        "mca-sentiment-analysis/src/app.py",
        "test_ngrok_connection.py"
    ]
    
    print(f"\n📝 Updating {len(files_to_update)} files...")
    updated_count = 0
    
    for file_path in files_to_update:
        if update_ngrok_url_in_file(file_path, new_base_url):
            updated_count += 1
    
    print(f"\n🎉 Successfully updated {updated_count}/{len(files_to_update)} files!")
    
    if updated_count > 0:
        print("\n🧪 Testing the new URL...")
        test_url(new_base_url)
        
        print(f"\n✅ Next steps:")
        print("1. Run 'python test_ngrok_connection.py' to verify connection")
        print("2. Start your Flask app: 'python feedback/app.py'")
        print("3. Test your sentiment analysis!")

def test_url(url):
    """Quick test of the new URL"""
    try:
        import requests
        headers = {"ngrok-skip-browser-warning": "true"}
        response = requests.get(url.replace('/api/generate', ''), headers=headers, timeout=10)
        
        if response.status_code == 200:
            print("✅ URL is accessible!")
        elif response.status_code == 403:
            print("⚠️  URL returns 403 - you may need ngrok authentication")
        else:
            print(f"⚠️  URL returns {response.status_code}")
            
    except Exception as e:
        print(f"⚠️  Could not test URL: {e}")

if __name__ == "__main__":
    main()