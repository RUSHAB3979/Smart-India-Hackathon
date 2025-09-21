# 🎯 SMART INDIA HACKATHON - PROJECT ORGANIZATION PLAN

## 📁 CURRENT PROJECT STRUCTURE ANALYSIS

Your project is indeed messy! Here's what I found:

### ❌ **REDUNDANT/MESSY FILES:**
- `app_combined.py` (duplicate)
- `app_original_backup.py` (backup)
- Multiple CSV files in different locations
- Duplicate static folders and templates
- Mixed AI service implementations
- Old test files scattered around

### ✅ **MAIN WORKING FILES:**
- `app.py` - **MAIN COMBINED FLASK APP** (Admin + Feedback)
- `ai_service.py` - **AI INTEGRATION SERVICE**
- `feedback.csv` - **MAIN DATA FILE**
- `templates/` - **ADMIN TEMPLATES**
- `feedback/templates/` - **PUBLIC FEEDBACK TEMPLATES**
- `static/` - **MAIN ASSETS**

---

## 🔧 **API CONFIGURATION LOCATIONS**

### 📍 **PRIMARY API ENDPOINT (NEEDS YOUR INPUT):**

**File:** `ai_service.py` 
**Lines:** 19 & 312
**Current URL:** `https://retrieval-craig-collective-saints.trycloudflare.com/api/generate`

```python
# CHANGE THIS URL TO YOUR OLLAMA API ENDPOINT:
def __init__(self, ollama_url: str = "YOUR_API_URL_HERE"):
```

### 📍 **BACKUP/TEST API LOCATIONS:**
1. `mca-sentiment-analysis/src/app.py` - Line 8: `http://localhost:11434/api/generate`
2. `mca-sentiment-analysis/src/api.py` - Line 18: `http://localhost:11434/api/generate`

---

## 🎯 **RECOMMENDED PROJECT REORGANIZATION**

### **STEP 1: Clean Directory Structure**
```
Smart-India-Hackathon/
├── 📁 app/                          # Main application
│   ├── app.py                      # Combined Flask app (KEEP)
│   ├── ai_service.py               # AI integration (KEEP)
│   └── config.py                   # Configuration file (NEW)
├── 📁 data/                         # Data files
│   └── feedback.csv                # Main data (KEEP)
├── 📁 templates/                    # All templates
│   ├── admin_dashboard.html        # Admin interface
│   ├── login.html                  # Authentication
│   └── feedback/                   # Public feedback templates
│       └── index.html              
├── 📁 static/                       # All assets
│   ├── css/                        # Stylesheets
│   ├── images/                     # Images
│   └── js/                         # JavaScript files
├── 📁 backups/                      # Backup files
│   ├── app_original_backup.py      # Move here
│   └── app_combined.py             # Move here
├── 📁 tools/                        # Utility tools
│   ├── test_ai.py                  # AI testing
│   ├── test_ngrok_connection.py    # Connection testing
│   └── cloudflare_updater.py       # URL updater
└── 📁 archive/                      # Old/unused modules
    ├── mca-sentiment-analysis/     # Move here
    ├── wordcloud/                  # Move here
    └── feedback/                   # Original feedback app
```

### **STEP 2: Create Configuration Management**

I'll create a `config.py` file for easy API management.

---

## ⚙️ **WHERE TO ENTER YOUR API URL**

You only need to change **ONE FILE**: `ai_service.py`

**Replace this line:**
```python
def __init__(self, ollama_url: str = "https://retrieval-craig-collective-saints.trycloudflare.com/api/generate"):
```

**With your API URL:**
```python
def __init__(self, ollama_url: str = "YOUR_NEW_API_URL_HERE"):
```

---

## 🚀 **NEXT STEPS**

1. **Tell me your new API URL** - I'll update it automatically
2. **Confirm reorganization** - I'll restructure the entire project
3. **Test everything** - Ensure all functionality works
4. **Create deployment guide** - Instructions for production

**What's your new Ollama API URL?** 🔗