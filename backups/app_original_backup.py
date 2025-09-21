# app.py
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import csv
import os
import time
from collections import Counter
from functools import lru_cache
from ai_service import get_sentiment_service, is_ai_service_available

app = Flask(__name__)
app.secret_key = "shubham_secret"

CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "feedback.csv")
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
    if "user" not in session:
        return redirect(url_for("login"))
    if session.get("admin") == True:
        return redirect(url_for("admin_dashboard"))

    act_index = request.args.get("act")
    selected_act = None
    if act_index is not None:
        try:
            act_index = int(act_index)
            selected_act = acts_list[act_index]
        except (ValueError, IndexError):
            selected_act = None

    if request.method == "POST":
        comment = request.form.get("comment", "").strip()
        act_title = request.form.get("act_title", selected_act['title'] if selected_act else "General")
        stakeholder_name = request.form.get("name", "Anonymous")
        stakeholder_category = request.form.get("category", "General Public")
        submission_date = request.form.get("submission_date", time.strftime("%Y-%m-%d"))

        # Read existing feedbacks to determine next id
        feedbacks = read_feedbacks()
        comment_id = len(feedbacks) + 1

        # Compute sentiment ONCE here and persist
        sentiment = analyze_sentiment(comment)

        # Append to CSV
        row = [comment_id, act_title, comment, stakeholder_name, stakeholder_category, submission_date, sentiment]
        append_feedback_row(row)

        # Redirect back (no heavy processing on redirect)
        return redirect(url_for("econsultation", act=act_index))

    feedbacks = read_feedbacks()
    sentiment_stats = get_sentiment_stats_cached()

    return render_template(
        "econsultation.html",
        selected_act=selected_act,
        feedbacks=feedbacks,
        total_comments=len(feedbacks),
        unique_stakeholders=len(feedbacks),
        sentiment_stats=sentiment_stats
    )

@app.route("/logout")
def logout():
    session.pop("user", None)
    session.pop("admin", None)
    return redirect(url_for("login"))

@app.route("/admin/delete/<int:comment_id>")
def delete_comment(comment_id):
    if not session.get("admin"):
        return redirect(url_for("login"))
    feedbacks = read_feedbacks()
    updated = [f for f in feedbacks if int(f.get('comment_id', 0)) != comment_id]
    # Re-index comment_id when rewriting
    for idx, f in enumerate(updated, start=1):
        f['comment_id'] = str(idx)
    rewrite_all_rows(updated)
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/delete_all")
def delete_all_comments():
    if not session.get("admin"):
        return redirect(url_for("login"))
    # reset CSV to header only
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(CSV_HEADERS)
    # invalidate caches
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
    print(f"Admin dashboard accessed. Session: {dict(session)}")
    if not session.get("admin"):
        print("Admin not in session, redirecting to login")
        return redirect(url_for("login"))
    print("Admin authenticated, loading dashboard")
    
    # Clear caches to ensure fresh data
    get_sentiment_stats_cached.cache_clear()
    get_enhanced_analytics_cached.cache_clear()
    
    # lightweight: read feedbacks and cached stats (fast)
    feedbacks = read_feedbacks()
    sentiment_stats = get_sentiment_stats_cached()
    enhanced = get_enhanced_analytics_cached()
    return render_template(
        "admin_dashboard.html",
        feedbacks=feedbacks,
        sentiment_stats=sentiment_stats,
        analytics=enhanced
    )

# Admin-only utility: recompute missing sentiments for rows that have no sentiment.
# This can be heavy if you have many rows, so it's an admin action you trigger manually.
@app.route("/admin/recompute_sentiments", methods=["POST", "GET"])
def admin_recompute_sentiments():
    if not session.get("admin"):
        return redirect(url_for("login"))

    feedbacks = read_feedbacks()
    changed = False
    
    # Force recompute ALL sentiments with improved AI
    for f in feedbacks:
        old_sentiment = f.get("sentiment", "")
        # Use the improved AI service to analyze sentiment
        sentiment_service = get_sentiment_service()
        result = sentiment_service.analyze_sentiment(f.get('comment_text', ''))
        
        # Get the highest confidence classification
        if result and not result.get("Error"):
            new_sentiment = max(result, key=result.get)
            f['sentiment'] = new_sentiment
            if old_sentiment != new_sentiment:
                changed = True
                print(f"Updated comment '{f.get('comment_text', '')[:50]}' from '{old_sentiment}' to '{new_sentiment}'")

    if changed:
        # rewrite whole CSV with new sentiment values
        rewrite_all_rows(feedbacks)
        # Clear caches
        get_sentiment_stats_cached.cache_clear()
        get_enhanced_analytics_cached.cache_clear()
        return jsonify({"status": "ok", "message": f"Recomputed all sentiments and updated CSV."})
    else:
        return jsonify({"status": "ok", "message": "No sentiment changes made."})

# ---------- AI API endpoints ----------
@app.route("/api/ai/sentiment", methods=["POST"])
def api_ai_sentiment():
    if not session.get("admin"):
        return jsonify({"error": "Unauthorized"}), 401
    data = request.get_json() or {}
    comment = data.get("comment", "")
    if not comment:
        return jsonify({"error": "No comment provided"}), 400
    try:
        sentiment_service = get_sentiment_service()
        result = sentiment_service.analyze_sentiment(comment)
        return jsonify({"sentiment": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def summarize_comment(comment):
    """Generate summary for a comment using AI service"""
    try:
        sentiment_service = get_sentiment_service()
        if hasattr(sentiment_service, 'generate_summary'):
            return sentiment_service.generate_summary(comment)
        else:
            # Fallback summary - first 50 words
            words = comment.split()
            if len(words) <= 50:
                return comment
            return " ".join(words[:50]) + "..."
    except Exception as e:
        print(f"Error generating summary: {e}")
        return "Summary generation failed"

@app.route("/api/ai/summary", methods=["POST"])
def api_ai_summary():
    if not session.get("admin"):
        return jsonify({"error": "Unauthorized"}), 401
    data = request.get_json() or {}
    comment = data.get("comment", "")
    if not comment:
        return jsonify({"error": "No comment provided"}), 400
    try:
        # Instead of AI service, call your summarizer
        summary = summarize_comment(comment)
        return jsonify({"summary": summary})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/ai/insights")
def api_ai_insights():
    if not session.get("admin"):
        return jsonify({"error": "Unauthorized"}), 401
    try:
        feedbacks = read_feedbacks()
        comments = [f.get('comment_text', '') for f in feedbacks if f.get('comment_text')]
        sentiment_service = get_sentiment_service()
        insights = sentiment_service.generate_insights(comments)
        return jsonify(insights)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/ai/status")
def api_ai_status():
    if not session.get("admin"):
        return jsonify({"error": "Unauthorized"}), 401
    ai_available = is_ai_service_available()
    return jsonify({"ai_available": ai_available, "service_type": "AI" if ai_available else "Fallback"})

# ---------- Run ----------
if __name__ == "__main__":
    app.run(debug=False)
