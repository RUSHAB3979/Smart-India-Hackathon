from flask import Flask, render_template, request, redirect, url_for
import pandas as pd
import csv
import os
from datetime import datetime

# --- App Initialization and Configuration ---
app = Flask(__name__)

# Point to the main admin dashboard CSV file
CSV_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "feedback.csv")
print(f"📁 Feedback CSV file path: {CSV_FILE}")

# --- Helper Functions ---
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

def ensure_csv_structure():
    """Ensure CSV file has correct headers for admin dashboard"""
    if not os.path.exists(CSV_FILE) or os.path.getsize(CSV_FILE) == 0:
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            # Match admin dashboard CSV structure
            writer.writerow(["comment_id", "act_title", "comment_text", "stakeholder_name", 
                           "stakeholder_category", "submission_date", "sentiment", "summary"])
        print("✅ Created CSV file with admin dashboard structure")

def get_stats():
    """Get basic statistics for display"""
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

# --- Main Web Page Route ---
@app.route("/", methods=["GET", "POST"])
def home():
    print("🚀 FEEDBACK FORM ACCESSED!")
    
    # Ensure CSV structure is correct
    ensure_csv_structure()
    
    # Handle form submission
    if request.method == "POST":
        name = request.form.get("name", "Anonymous")
        comment = request.form.get("comment", "").strip()
        
        if comment:
            comment_id = get_next_comment_id()
            current_date = datetime.now().strftime("%Y-%m-%d")
            
            # Save to main admin CSV with proper structure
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
            return redirect(url_for("home"))
    
    # Get basic stats for display
    total_comments, unique_stakeholders = get_stats()
    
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

# --- Run the App ---
if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)