"""
Quick API URL Updater for Smart India Hackathon
Updates the Ollama API URL across all relevant files
"""

import os
import re

def update_api_url(new_url):
    """Update API URL in all relevant files"""
    
    print(f"🔄 Updating API URL to: {new_url}")
    print("=" * 60)
    
    files_to_update = [
        {
            "file": "ai_service.py",
            "pattern": r'ollama_url: str = "[^"]*"',
            "replacement": f'ollama_url: str = "{new_url}"',
            "description": "Main AI Service"
        },
        {
            "file": "ai_service.py", 
            "pattern": r'AISentimentService\("[^"]*"\)',
            "replacement": f'AISentimentService("{new_url}")',
            "description": "AI Service Instance"
        },
        {
            "file": "config.py",
            "pattern": r'AI_SERVICE_URL = "[^"]*"',
            "replacement": f'AI_SERVICE_URL = "{new_url}"',
            "description": "Configuration File"
        }
    ]
    
    updated_files = []
    
    for file_info in files_to_update:
        file_path = file_info["file"]
        
        if os.path.exists(file_path):
            try:
                # Read file content
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Update content
                original_content = content
                content = re.sub(file_info["pattern"], file_info["replacement"], content)
                
                # Write back if changed
                if content != original_content:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    
                    print(f"   ✅ Updated: {file_path} ({file_info['description']})")
                    updated_files.append(file_path)
                else:
                    print(f"   ℹ️  No changes needed: {file_path}")
                    
            except Exception as e:
                print(f"   ❌ Error updating {file_path}: {e}")
        else:
            print(f"   ⚠️  File not found: {file_path}")
    
    print("\n" + "=" * 60)
    if updated_files:
        print(f"✅ Successfully updated {len(updated_files)} files!")
        print("🚀 Your application is now ready with the new API URL!")
        print("\n💡 To test the connection, run: python test_ngrok_connection.py")
    else:
        print("ℹ️  No files were updated. Check if the URL is already current.")

def main():
    """Main function"""
    
    print("🔧 SMART INDIA HACKATHON - API URL UPDATER")
    print("=" * 60)
    
    # Get current URL
    current_url = "https://retrieval-craig-collective-saints.trycloudflare.com/api/generate"
    print(f"📡 Current URL: {current_url}")
    
    # Get new URL from user
    print("\n🔗 Enter your new Ollama API URL:")
    print("   Example: https://your-ngrok-url.ngrok.io/api/generate")
    print("   Example: https://your-cloudflare-tunnel.trycloudflare.com/api/generate")
    print("   Example: http://localhost:11434/api/generate")
    
    new_url = input("\n🔗 New API URL: ").strip()
    
    if not new_url:
        print("❌ No URL provided. Exiting.")
        return
    
    # Validate URL format
    if not (new_url.startswith("http://") or new_url.startswith("https://")):
        print("❌ Invalid URL format. URL must start with http:// or https://")
        return
    
    # Confirm update
    print(f"\n⚠️  About to update API URL from:")
    print(f"   OLD: {current_url}")
    print(f"   NEW: {new_url}")
    
    confirm = input("\n❓ Continue? (y/N): ").strip().lower()
    
    if confirm in ['y', 'yes']:
        update_api_url(new_url)
    else:
        print("❌ Update cancelled.")

if __name__ == "__main__":
    main()