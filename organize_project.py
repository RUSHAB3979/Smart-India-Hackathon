"""
Project Organization Script for Smart India Hackathon
Automatically organizes and cleans up the messy project structure
"""

import os
import shutil
from pathlib import Path
import json

def create_directory_structure():
    """Create the organized directory structure"""
    
    directories = [
        "app",
        "data", 
        "templates/feedback",
        "static/css",
        "static/images", 
        "static/js",
        "backups",
        "tools",
        "archive"
    ]
    
    print("📁 Creating organized directory structure...")
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"   ✅ Created: {directory}/")

def move_main_files():
    """Move main application files to app/ directory"""
    
    main_files = [
        "app.py",
        "ai_service.py", 
        "config.py"
    ]
    
    print("\n📦 Moving main application files...")
    
    for file in main_files:
        if os.path.exists(file):
            try:
                if os.path.exists(f"app/{file}"):
                    os.remove(f"app/{file}")
                shutil.move(file, f"app/{file}")
                print(f"   ✅ Moved: {file} → app/{file}")
            except Exception as e:
                print(f"   ❌ Error moving {file}: {e}")

def move_data_files():
    """Move data files to data/ directory"""
    
    data_files = [
        "feedback.csv"
    ]
    
    print("\n💾 Moving data files...")
    
    for file in data_files:
        if os.path.exists(file):
            try:
                if os.path.exists(f"data/{file}"):
                    os.remove(f"data/{file}")
                shutil.move(file, f"data/{file}")
                print(f"   ✅ Moved: {file} → data/{file}")
            except Exception as e:
                print(f"   ❌ Error moving {file}: {e}")

def organize_templates():
    """Organize template files"""
    
    print("\n🎨 Organizing templates...")
    
    # Move main templates
    if os.path.exists("templates"):
        try:
            # Copy main template files
            for file in os.listdir("templates"):
                if file.endswith(".html"):
                    src = f"templates/{file}"
                    if file == "index.html":
                        # This is the feedback index, move to feedback subfolder
                        dst = f"templates/feedback/{file}"
                    else:
                        dst = f"templates/{file}"
                    
                    if os.path.exists(dst):
                        os.remove(dst)
                    shutil.copy2(src, dst)
                    print(f"   ✅ Organized: {src} → {dst}")
        except Exception as e:
            print(f"   ❌ Error organizing templates: {e}")
    
    # Move feedback templates
    if os.path.exists("feedback/templates"):
        try:
            for file in os.listdir("feedback/templates"):
                if file.endswith(".html"):
                    src = f"feedback/templates/{file}"
                    dst = f"templates/feedback/{file}"
                    
                    if os.path.exists(dst):
                        os.remove(dst)
                    shutil.copy2(src, dst)
                    print(f"   ✅ Moved: {src} → {dst}")
        except Exception as e:
            print(f"   ❌ Error moving feedback templates: {e}")

def organize_static_files():
    """Organize static files (CSS, JS, Images)"""
    
    print("\n🎨 Organizing static files...")
    
    # Organize main static files
    if os.path.exists("static"):
        try:
            for file in os.listdir("static"):
                src = f"static/{file}"
                
                if file.endswith((".css")):
                    dst = f"static/css/{file}"
                elif file.endswith((".js")):
                    dst = f"static/js/{file}"
                elif file.endswith((".jpg", ".jpeg", ".png", ".gif", ".JPG", ".PNG")):
                    dst = f"static/images/{file}"
                else:
                    continue  # Keep other files in main static
                
                if os.path.isfile(src):
                    if os.path.exists(dst):
                        os.remove(dst)
                    shutil.copy2(src, dst)
                    print(f"   ✅ Organized: {src} → {dst}")
        except Exception as e:
            print(f"   ❌ Error organizing static files: {e}")
    
    # Move feedback static files
    if os.path.exists("feedback/static"):
        try:
            for file in os.listdir("feedback/static"):
                src = f"feedback/static/{file}"
                
                if file.endswith((".css")):
                    dst = f"static/css/feedback_{file}"
                elif file.endswith((".jpg", ".jpeg", ".png", ".gif", ".JPG", ".PNG")):
                    dst = f"static/images/{file}"
                else:
                    continue
                
                if os.path.isfile(src):
                    if os.path.exists(dst):
                        os.remove(dst)
                    shutil.copy2(src, dst)
                    print(f"   ✅ Moved: {src} → {dst}")
        except Exception as e:
            print(f"   ❌ Error moving feedback static files: {e}")

def move_backup_files():
    """Move backup files to backups/ directory"""
    
    backup_files = [
        "app_combined.py",
        "app_original_backup.py"
    ]
    
    print("\n💾 Moving backup files...")
    
    for file in backup_files:
        if os.path.exists(file):
            try:
                if os.path.exists(f"backups/{file}"):
                    os.remove(f"backups/{file}")
                shutil.move(file, f"backups/{file}")
                print(f"   ✅ Moved: {file} → backups/{file}")
            except Exception as e:
                print(f"   ❌ Error moving {file}: {e}")

def move_tool_files():
    """Move utility tools to tools/ directory"""
    
    tool_files = [
        "test_ai.py",
        "test_classification.py", 
        "test_ngrok_connection.py",
        "test_stats.py",
        "cloudflare_updater.py",
        "update_ngrok_url.py",
        "setup_ai.py"
    ]
    
    print("\n🔧 Moving tool files...")
    
    for file in tool_files:
        if os.path.exists(file):
            try:
                if os.path.exists(f"tools/{file}"):
                    os.remove(f"tools/{file}")
                shutil.move(file, f"tools/{file}")
                print(f"   ✅ Moved: {file} → tools/{file}")
            except Exception as e:
                print(f"   ❌ Error moving {file}: {e}")

def archive_old_modules():
    """Move old/unused modules to archive"""
    
    old_modules = [
        "mca-sentiment-analysis",
        "wordcloud",
        "feedback"
    ]
    
    print("\n📦 Archiving old modules...")
    
    for module in old_modules:
        if os.path.exists(module):
            try:
                dst = f"archive/{module}"
                if os.path.exists(dst):
                    shutil.rmtree(dst)
                shutil.move(module, dst)
                print(f"   ✅ Archived: {module} → archive/{module}")
            except Exception as e:
                print(f"   ❌ Error archiving {module}: {e}")

def create_new_main_app():
    """Create a new main app.py file with updated paths"""
    
    print("\n🚀 Creating new main application file...")
    
    try:
        with open("app/app.py", "r", encoding="utf-8") as f:
            content = f.read()
        
        # Update file paths in the content
        content = content.replace(
            'CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "feedback.csv")',
            'CSV_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "feedback.csv")'
        )
        
        # Update template configuration
        content = content.replace(
            "template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')",
            "template_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'templates')"
        )
        
        content = content.replace(
            "feedback_template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'feedback', 'templates')",
            "feedback_template_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'templates', 'feedback')"
        )
        
        # Write the new main app file
        with open("app.py", "w", encoding="utf-8") as f:
            f.write(content)
        
        print("   ✅ Created: app.py (main entry point)")
        
        # Also copy config file to root
        if os.path.exists("app/config.py"):
            shutil.copy2("app/config.py", "config.py")
            print("   ✅ Created: config.py (configuration)")
        
    except Exception as e:
        print(f"   ❌ Error creating main app: {e}")

def update_import_paths():
    """Update import paths in the reorganized files"""
    
    print("\n🔄 Updating import paths...")
    
    try:
        # Update main app.py imports
        if os.path.exists("app.py"):
            with open("app.py", "r", encoding="utf-8") as f:
                content = f.read()
            
            # Update relative imports
            content = content.replace(
                "from ai_service import",
                "from app.ai_service import"
            )
            
            with open("app.py", "w", encoding="utf-8") as f:
                f.write(content)
            
            print("   ✅ Updated import paths in app.py")
    
    except Exception as e:
        print(f"   ❌ Error updating imports: {e}")

def create_organization_summary():
    """Create a summary of the organization"""
    
    summary = {
        "reorganization_completed": True,
        "timestamp": "2025-09-21",
        "structure": {
            "app/": "Main application files (app.py, ai_service.py, config.py)",
            "data/": "Data files (feedback.csv)",
            "templates/": "All HTML templates (admin + feedback)",
            "static/": "Organized static files (css/, images/, js/)",
            "backups/": "Backup files for safety",
            "tools/": "Utility and testing tools", 
            "archive/": "Old/unused modules"
        },
        "api_configuration": {
            "primary_file": "app/ai_service.py",
            "config_file": "config.py",
            "current_url": "https://retrieval-craig-collective-saints.trycloudflare.com/api/generate"
        }
    }
    
    with open("ORGANIZATION_SUMMARY.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    
    print("\n📋 Organization summary created: ORGANIZATION_SUMMARY.json")

def main():
    """Main organization function"""
    
    print("🚀 SMART INDIA HACKATHON - PROJECT ORGANIZATION")
    print("=" * 60)
    
    # Check if we're in the right directory
    if not os.path.exists("app.py"):
        print("❌ Error: app.py not found. Please run this script from the project root directory.")
        return
    
    try:
        # Step 1: Create directory structure
        create_directory_structure()
        
        # Step 2: Move files to appropriate locations
        move_main_files()
        move_data_files()
        organize_templates()
        organize_static_files() 
        move_backup_files()
        move_tool_files()
        archive_old_modules()
        
        # Step 3: Create updated main files
        create_new_main_app()
        update_import_paths()
        
        # Step 4: Create summary
        create_organization_summary()
        
        print("\n" + "=" * 60)
        print("✅ PROJECT ORGANIZATION COMPLETED SUCCESSFULLY!")
        print("\n📁 New Structure:")
        print("   app/           - Main application")
        print("   data/          - Data files") 
        print("   templates/     - All templates")
        print("   static/        - Organized assets")
        print("   backups/       - Backup files")
        print("   tools/         - Utility tools")
        print("   archive/       - Old modules")
        print("\n🔧 To update API URL, edit: app/ai_service.py")
        print("🚀 To run the app: python app.py")
        
    except Exception as e:
        print(f"\n❌ Error during organization: {e}")
        print("💡 You may need to run this script with administrator privileges.")

if __name__ == "__main__":
    main()