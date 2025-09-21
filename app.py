# app.py - Merged admin dashboard and feedback form
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import csv
import os
import sys
import time
import pandas as pd
from datetime import datetime
from collections import Counter
from functools import lru_cache
from wordcloud import WordCloud
import io
import base64

# Add the current directory to Python path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import AI service from app directory
from app.ai_service import get_sentiment_service, is_ai_service_available

# Initialize Flask app with multiple template directories
from jinja2 import FileSystemLoader, ChoiceLoader

# Define template directories
template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
feedback_template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates', 'feedback')

app = Flask(__name__)
my_loader = ChoiceLoader([
    app.jinja_loader,  # Keep default loader first
    FileSystemLoader(template_dir),
    FileSystemLoader(feedback_template_dir)
])
app.jinja_loader = my_loader

app.secret_key = "shubham_secret"

CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "feedback.csv")
CSV_HEADERS = [
    "comment_id", "act_title", "comment_text",
    "stakeholder_name", "stakeholder_category",
    "submission_date", "sentiment", "summary"
]

# Initialize CSV file (create if missing, add sentiment column if missing)
def ensure_csv_initialized():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADERS)
        return

    # If file exists but header missing 'sentiment', rewrite with added column (no heavy analysis)
    with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        try:
            header = next(reader)
        except StopIteration:
            # empty file -> write header
            with open(CSV_FILE, "w", newline="", encoding="utf-8") as fw:
                writer = csv.writer(fw)
                writer.writerow(CSV_HEADERS)
            return

    if "sentiment" not in header:
        # Read all rows and write back with empty sentiment cell to preserve data quickly
        rows = []
        with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader, None)  # skip old header
            for row in reader:
                # ensure row has same number of cols as original header; append '' for sentiment
                rows.append(row + [""])
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADERS)
            for i, row in enumerate(rows, start=1):
                # if older file lacked comment_id, ensure first col is comment id
                if len(row) < len(CSV_HEADERS):
                    # pad to expected length
                    row = row + [""] * (len(CSV_HEADERS) - len(row))
                writer.writerow(row)

ensure_csv_initialized()

# Dummy acts list
acts_list = [
    {"title": "Companies Act, 2013", "image": "companies-act.jpg", "pdf": "companies-act-2013.pdf", "description": "Governs incorporation of companies."},
    {"title": "LLP Act, 2008", "image": "llp-act.jpg", "pdf": "llp-act-2008.pdf", "description": "Regulates LLPs in India."}
]

# ---------- Feedback Form Helper Functions ----------
def get_next_comment_id():
    """Get the next available comment ID"""
    try:
        if os.path.exists(CSV_FILE):
            df = pd.read_csv(CSV_FILE)
            if len(df) > 0:
                return df['comment_id'].max() + 1
        return 1
    except Exception as e:
        print(f"Error getting next ID: {e}")
        return 1

def get_feedback_stats():
    """Get basic statistics for feedback form display"""
    try:
        if os.path.exists(CSV_FILE):
            df = pd.read_csv(CSV_FILE)
            total_comments = len(df)
            unique_stakeholders = df['stakeholder_name'].nunique() if 'stakeholder_name' in df.columns else total_comments
            return total_comments, unique_stakeholders
        return 0, 0
    except Exception as e:
        print(f"Error getting stats: {e}")
        return 0, 0

# ---------- Sentiment utilities ----------
def analyze_sentiment_fallback(comment):
    """
    Fallback rule-based sentiment analysis
    Returns one of: 'Supportive', 'Neutral', 'Concerns'
    """
    if not comment:
        return "Neutral"
    comment_l = comment.lower()

    positive_words = [
        'support', 'good', 'excellent', 'great', 'approve', 'beneficial',
        'welcome', 'appreciate', 'thank', 'satisfied', 'pleased', 'commend'
    ]
    negative_words = [
        'oppose', 'against', 'disagree', 'concern', 'problem', 'issue',
        'bad', 'harm', 'worry', 'criticize', 'reject', 'complaint'
    ]
    neutral_words = [
        'question', 'clarify', 'explain', 'suggest', 'recommend', 'propose', 'amend'
    ]

    pos = sum(1 for w in positive_words if w in comment_l)
    neg = sum(1 for w in negative_words if w in comment_l)
    neu = sum(1 for w in neutral_words if w in comment_l)

    if pos > neg and pos > 0:
        return "Supportive"
    if neg > pos and neg > 0:
        return "Concerns"
    if neu > 0:
        return "Neutral"
    return "Neutral"

def analyze_sentiment(comment):
    """
    Use AI sentiment service if available; fallback to rule-based.
    Returns: 'Supportive', 'Neutral', 'Concerns' (or other labels if AI returns)
    """
    if not comment:
        return "Neutral"
    try:
        sentiment_service = get_sentiment_service()
        if sentiment_service:
            result = sentiment_service.analyze_sentiment(comment)
            # Expecting result to be dict {label: confidence} or string label
            if isinstance(result, dict) and result:
                best = max(result.items(), key=lambda x: x[1])
                if best[1] > 0.5:
                    return best[0]
            if isinstance(result, str) and result:
                return result
    except Exception as e:
        # log and fallback
        print(f"[analyze_sentiment] AI service failed: {e}")
    return analyze_sentiment_fallback(comment)

# ---------- CSV helpers ----------
def read_feedbacks():
    """
    Read CSV and return list of dicts. DOES NOT run analysis.
    Assumes CSV contains 'sentiment' column.
    """
    feedbacks = []
    try:
        with open(CSV_FILE, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # normalize keys
                if not row.get("comment_text"):
                    continue
                feedbacks.append(row)
        return feedbacks
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return []

def append_feedback_row(row):
    """
    Append a row (list or iterable) to CSV.
    """
    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(row)
    # invalidate caches
    get_sentiment_stats_cached.cache_clear()
    get_enhanced_analytics_cached.cache_clear()

def rewrite_all_rows(rows):
    """
    Rewrite entire CSV file with provided rows (list of dicts).
    Caller must ensure rows contain all CSV_HEADERS keys.
    """
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(CSV_HEADERS)
        for r in rows:
            writer.writerow([r.get(h, "") for h in CSV_HEADERS])
    # invalidate caches
    get_sentiment_stats_cached.cache_clear()
    get_enhanced_analytics_cached.cache_clear()

# ---------- Analytics (cached) ----------
@lru_cache(maxsize=1)
def get_sentiment_stats_cached():
    feedbacks = read_feedbacks()
    return calculate_sentiment_stats(feedbacks)

def calculate_sentiment_stats(feedbacks):
    """
    Calculate sentiment percentages from precomputed 'sentiment' field in each feedback.
    """
    if not feedbacks:
        return {'Supportive': 0, 'Opposed': 0, 'Suggesting an amendment': 0, 'Asking a question': 0}
    sentiments = [f.get("sentiment", "Neutral") or "Neutral" for f in feedbacks]
    counts = Counter(sentiments)
    total = len(sentiments)
    stats = {}
    for label in ['Supportive', 'Opposed', 'Suggesting an amendment', 'Asking a question']:
        stats[label] = round((counts.get(label, 0) / total) * 100) if total else 0
    return stats

@lru_cache(maxsize=1)
def get_enhanced_analytics_cached():
    feedbacks = read_feedbacks()
    return calculate_enhanced_analytics(feedbacks)

def calculate_enhanced_analytics(feedbacks):
    """
    Non-expensive analytics based on existing fields (sentiment in CSV).
    """
    if not feedbacks:
        return {
            'total_comments': 0,
            'unique_stakeholders': 0,
            'total_drafts': 0,
            'avg_sentiment': 0,
            'category_distribution': {},
            'timeline_data': [],
            'recent_activity': []
        }

    total_comments = len(feedbacks)
    unique_stakeholders = len(set(f.get('stakeholder_name', 'Anonymous') for f in feedbacks))
    total_drafts = len(set(f.get('act_title', '') for f in feedbacks))

    sentiment_map = {'Supportive': 1, 'Concerns': -1}
    sentiment_scores = [sentiment_map.get(f.get('sentiment', ''), 0) for f in feedbacks]
    avg_sentiment = round(sum(sentiment_scores) / len(sentiment_scores), 2) if sentiment_scores else 0

    categories = [f.get('stakeholder_category', 'General Public') for f in feedbacks]
    category_distribution = dict(Counter(categories))

    # Simple timeline by comment_id (not ideal, but preserved from original)
    timeline_data = []
    max_points = min(total_comments, 7)
    for i in range(1, max_points + 1):
        day_comments = [f for f in feedbacks if int(f.get('comment_id', 0)) <= i]
        timeline_data.append({'date': f'Day {i}', 'count': len(day_comments)})

    recent_activity = feedbacks[-5:] if len(feedbacks) > 5 else feedbacks

    return {
        'total_comments': total_comments,
        'unique_stakeholders': unique_stakeholders,
        'total_drafts': total_drafts,
        'avg_sentiment': avg_sentiment,
        'category_distribution': category_distribution,
        'timeline_data': timeline_data,
        'recent_activity': recent_activity
    }

# ---------- Wordcloud Generation ----------
def generate_wordcloud_image():
    """
    Generate a wordcloud from all feedback comments and return as base64 image string.
    """
    try:
        feedbacks = read_feedbacks()
        if not feedbacks:
            return None
        
        # Combine all comment text
        text_corpus = " ".join([f.get('comment_text', '') for f in feedbacks if f.get('comment_text', '').strip()])
        
        if not text_corpus.strip():
            return None
        
        # Generate wordcloud
        wordcloud = WordCloud(
            width=1000,
            height=600,
            background_color="white",
            colormap="tab10",
            collocations=False,
            max_words=100
        ).generate(text_corpus)
        
        # Convert to base64 image for web display
        img_buffer = io.BytesIO()
        wordcloud.to_image().save(img_buffer, format='PNG')
        img_buffer.seek(0)
        img_base64 = base64.b64encode(img_buffer.getvalue()).decode('utf-8')
        
        return img_base64
        
    except Exception as e:
        print(f"Error generating wordcloud: {e}")
        return None

def save_wordcloud_to_static():
    """
    Generate and save wordcloud to static/images/wordcloud.png
    """
    try:
        feedbacks = read_feedbacks()
        if not feedbacks:
            return False
        
        # Combine all comment text
        text_corpus = " ".join([f.get('comment_text', '') for f in feedbacks if f.get('comment_text', '').strip()])
        
        if not text_corpus.strip():
            return False
        
        # Generate wordcloud
        wordcloud = WordCloud(
            width=1000,
            height=600,
            background_color="white",
            colormap="tab10",
            collocations=False,
            max_words=100
        ).generate(text_corpus)
        
        # Ensure static/images directory exists
        static_images_dir = os.path.join(app.static_folder, 'images')
        os.makedirs(static_images_dir, exist_ok=True)
        
        # Save wordcloud image
        wordcloud_path = os.path.join(static_images_dir, 'wordcloud.png')
        wordcloud.to_file(wordcloud_path)
        
        print(f"✅ Wordcloud saved to: {wordcloud_path}")
        return True
        
    except Exception as e:
        print(f"❌ Error saving wordcloud: {e}")
        return False

# ---------- Routes ----------
@app.route("/", methods=["GET", "POST"])
def login():
    # simple login (kept as-is)
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        print(f"Login attempt: {username}/{password}")

        if username == "admin" and password == "admin123":
            session["admin"] = True
            session["user"] = username
            print("Admin login successful, setting session")
            return redirect(url_for("admin_dashboard"))

        elif username == "Shubham" and password == "0604":
            session["user"] = username
            session["admin"] = False
            return redirect(url_for("home"))

        else:
            print("Invalid credentials")
            return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")

@app.route("/home")
def home():
    if "user" not in session:
        return redirect(url_for("login"))
    if session.get("admin"):
        return redirect(url_for("admin_dashboard"))
    return render_template("home.html", user=session["user"])

@app.route("/acts")
def acts():
    return render_template("acts.html", acts=acts_list)

@app.route("/econsultation", methods=["GET", "POST"])
def econsultation():
    """
    Modified to use feedback form (index.html from feedback/templates)
    Public users can submit feedback without AI analysis
    """
    if "user" not in session:
        return redirect(url_for("login"))
    if session.get("admin") == True:
        return redirect(url_for("admin_dashboard"))

    print("🚀 FEEDBACK FORM ACCESSED via /econsultation!")
    
    # Handle form submission
    if request.method == "POST":
        name = request.form.get("name", "Anonymous")
        comment = request.form.get("comment", "").strip()
        
        if comment:
            comment_id = get_next_comment_id()
            current_date = datetime.now().strftime("%Y-%m-%d")
            
            # Save to admin CSV with proper structure (no AI analysis)
            with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                # Format: comment_id, act_title, comment_text, stakeholder_name, stakeholder_category, submission_date, sentiment, summary
                writer.writerow([
                    comment_id,
                    "General",  # Default act title
                    comment,
                    name,
                    "General Public",  # Default category
                    current_date,
                    "",  # Empty sentiment - admin will analyze
                    ""   # Empty summary - admin will generate
                ])
            
            print(f"✅ Comment {comment_id} saved to admin CSV")
            return redirect(url_for("econsultation"))
    
    # Get basic stats for display
    total_comments, unique_stakeholders = get_feedback_stats()
    
    # Simple sentiment data for display (no real analysis)
    sentiment_data = {
        "pending_analysis": total_comments,
        "analyzed_by_admin": 0
    }
    
    return render_template('index.html', 
                         total_comments=total_comments, 
                         unique_stakeholders=unique_stakeholders,
                         sentiment_data=sentiment_data,
                         message="Comments are submitted to admin for AI analysis")

@app.route("/logout")
def logout():
    session.pop("user", None)
    session.pop("admin", None)
    return redirect(url_for("login"))

@app.route("/admin/delete/<int:comment_id>")
def admin_delete_comment(comment_id):
    if not session.get("admin"):
        return redirect(url_for("login"))
    
    feedbacks = read_feedbacks()
    # Filter out the comment to delete
    updated_feedbacks = [f for f in feedbacks if int(f.get("comment_id", 0)) != comment_id]
    rewrite_all_rows(updated_feedbacks)
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/delete_all")
def admin_delete_all():
    if not session.get("admin"):
        return redirect(url_for("login"))
    
    # Clear all data but keep headers
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(CSV_HEADERS)
    get_sentiment_stats_cached.cache_clear()
    get_enhanced_analytics_cached.cache_clear()
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    session.pop("user", None)
    return redirect(url_for("login"))

@app.route("/admin_dashboard")
def admin_dashboard():
    if not session.get("admin"):
        return redirect(url_for("login"))
    
    print(f"Admin dashboard accessed. Session: {dict(session)}")
    print("Admin authenticated, loading dashboard")
    
    feedbacks = read_feedbacks()
    analytics = get_enhanced_analytics_cached()
    
    # Check if wordcloud image exists
    wordcloud_path = os.path.join(app.static_folder, 'images', 'wordcloud.png')
    wordcloud_exists = os.path.exists(wordcloud_path)
    
    return render_template(
        "admin_dashboard.html",
        feedbacks=feedbacks,
        analytics=analytics,
        sentiment_stats=get_sentiment_stats_cached(),
        ai_available=is_ai_service_available(),
        wordcloud_image=wordcloud_exists
    )

@app.route("/admin/recompute_sentiments", methods=["POST", "GET"])
def admin_recompute_sentiments():
    """
    Admin-only route to recompute sentiments using AI.
    Forces reanalysis of all comments with empty sentiment.
    """
    if not session.get("admin"):
        return jsonify({"error": "Unauthorized"}), 403
    
    try:
        feedbacks = read_feedbacks()
        updated_count = 0
        
        for feedback in feedbacks:
            # Only analyze comments without sentiment or with empty sentiment
            if not feedback.get("sentiment") or feedback.get("sentiment").strip() == "":
                comment = feedback.get("comment_text", "")
                if comment:
                    sentiment = analyze_sentiment(comment)
                    feedback["sentiment"] = sentiment
                    updated_count += 1
        
        # Rewrite the CSV with updated sentiments
        rewrite_all_rows(feedbacks)
        
        return jsonify({
            "success": True,
            "message": f"Recomputed sentiments for {updated_count} comments",
            "updated_count": updated_count
        })
        
    except Exception as e:
        print(f"Error in recompute_sentiments: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/ai/sentiment", methods=["POST"])
def api_ai_sentiment():
    """API endpoint for AI sentiment analysis"""
    if not session.get("admin"):
        return jsonify({"error": "Unauthorized"}), 403
    
    try:
        data = request.get_json()
        comment = data.get("comment", "")
        
        if not comment:
            return jsonify({"error": "No comment provided"}), 400
        
        sentiment = analyze_sentiment(comment)
        return jsonify({
            "sentiment": sentiment,
            "confidence": 0.8  # placeholder confidence
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/ai/summary", methods=["POST"])
def api_ai_summary():
    """API endpoint for AI summary generation"""
    if not session.get("admin"):
        return jsonify({"error": "Unauthorized"}), 403
    
    try:
        data = request.get_json()
        comment = data.get("comment", "")
        
        print(f"📝 Summary request for comment: {comment[:50]}...")
        
        if not comment:
            return jsonify({"error": "No comment provided"}), 400
        
        # Use AI service for summary generation
        try:
            sentiment_service = get_sentiment_service()
            if sentiment_service and hasattr(sentiment_service, 'generate_summary'):
                print("🤖 Using AI service for summary generation")
                summary = sentiment_service.generate_summary(comment)
                print(f"✅ AI Generated summary: {summary}")
            else:
                print("⚠️ AI service not available, using fallback")
                # Fallback to simple truncation if AI service not available
                summary = comment[:100] + "..." if len(comment) > 100 else comment
        except Exception as e:
            print(f"❌ AI summary generation failed: {e}")
            # Fallback to simple truncation
            summary = comment[:100] + "..." if len(comment) > 100 else comment
            
        return jsonify({"summary": summary})
    
    except Exception as e:
        print(f"❌ API summary error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/ai/insights")
def api_ai_insights():
    """API endpoint for AI insights"""
    if not session.get("admin"):
        return jsonify({"error": "Unauthorized"}), 403
    
    try:
        feedbacks = read_feedbacks()
        insights = {
            "total_feedback": len(feedbacks),
            "sentiment_distribution": get_sentiment_stats_cached(),
            "trends": "Mostly positive feedback with constructive suggestions"
        }
        return jsonify(insights)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/ai/status")
def api_ai_status():
    """API endpoint to check AI service status"""
    return jsonify({
        "available": is_ai_service_available(),
        "service": "Ollama LLM via ngrok"
    })

@app.route("/api/wordcloud/generate", methods=["POST"])
def api_generate_wordcloud():
    """API endpoint to generate and save wordcloud"""
    if not session.get("admin"):
        return jsonify({"error": "Unauthorized"}), 403
    
    try:
        success = save_wordcloud_to_static()
        if success:
            return jsonify({"success": True, "message": "Wordcloud generated successfully"})
        else:
            return jsonify({"success": False, "message": "No comments available for wordcloud"})
    
    except Exception as e:
        print(f"❌ Wordcloud generation error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/wordcloud/status")
def api_wordcloud_status():
    """Check if wordcloud image exists"""
    try:
        wordcloud_path = os.path.join(app.static_folder, 'images', 'wordcloud.png')
        exists = os.path.exists(wordcloud_path)
        return jsonify({"exists": exists})
    except Exception as e:
        return jsonify({"exists": False, "error": str(e)})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)