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
        elif response.status_code == 404:
            print("❌ 404 Not Found - ngrok tunnel is likely inactive or URL is wrong")
            return "Tunnel_Down"
        elif response.status_code != 200:
            print(f"❌ HTTP {response.status_code}: {response.text[:200]}")
            return "HTTP_Error"
            
        response.raise_for_status()
        data = json.loads(response.text)
        result = data.get('response', 'Unknown').strip()
        print(f"✅ AI Classification: {result}")
        return result
        
    except requests.exceptions.Timeout:
        print("❌ Request timeout - AI model may be loading or processing")
        return "Timeout"
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed - check if ngrok tunnel is active")
        return "Connection_Failed"
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON response: {e}")
        return "Invalid_Response"
    except Exception as e:
        print(f"❌ Unexpected error: {type(e).__name__}: {e}")
        return "Error"

# --- Sentiment Percentage Calculation Function ---
def calculate_sentiment_percentages(sentiment_data, total_comments):
    """Calculate percentages for sentiment categories and map to chart categories"""
    if total_comments == 0:
        return {
            'supportive': {'count': 0, 'percentage': 25},
            'suggesting': {'count': 0, 'percentage': 25},  # New category
            'concerns': {'count': 0, 'percentage': 25},
            'questions': {'count': 0, 'percentage': 25},
            'neutral': {'count': 0, 'percentage': 0}  # Include neutral in default
        }
    
    # Map AI categories to chart categories (handle both long and short forms)
    supportive_count = sentiment_data.get('Supportive', 0)
    opposed_count = sentiment_data.get('Opposed', 0)
    suggesting_count = (sentiment_data.get('Suggesting an amendment', 0) + 
                       sentiment_data.get('Suggesting', 0))  # Handle both forms
    asking_count = (sentiment_data.get('Asking a question', 0) + 
                   sentiment_data.get('Asking', 0))  # Handle both forms
    
    # Keep "Suggesting amendment" as separate category, only "Opposed" is "Concerns"
    concerns_count = opposed_count
    
    # Error cases (connection issues, etc.) count as neutral
    error_count = (sentiment_data.get('Error', 0) + 
                   sentiment_data.get('Unknown', 0) +
                   sentiment_data.get('Connection_Error', 0) + 
                   sentiment_data.get('Tunnel_Down', 0) +
                   sentiment_data.get('HTTP_Error', 0) + 
                   sentiment_data.get('Timeout', 0) +
                   sentiment_data.get('Connection_Failed', 0) + 
                   sentiment_data.get('Invalid_Response', 0))
    
    # Calculate percentages
    supportive_pct = round((supportive_count / total_comments) * 100) if total_comments > 0 else 0
    suggesting_pct = round((suggesting_count / total_comments) * 100) if total_comments > 0 else 0
    concerns_pct = round((concerns_count / total_comments) * 100) if total_comments > 0 else 0
    questions_pct = round((asking_count / total_comments) * 100) if total_comments > 0 else 0
    neutral_pct = round((error_count / total_comments) * 100) if total_comments > 0 else 0
    
    # Ensure percentages add up to 100% (handle rounding)
    total_pct = supportive_pct + suggesting_pct + concerns_pct + questions_pct + neutral_pct
    if total_pct != 100 and total_comments > 0:
        # Add difference to the largest category
        max_category = max(
            [('supportive', supportive_pct), ('suggesting', suggesting_pct), ('concerns', concerns_pct), 
             ('questions', questions_pct), ('neutral', neutral_pct)],
            key=lambda x: x[1]
        )[0]
        
        if max_category == 'supportive':
            supportive_pct += (100 - total_pct)
        elif max_category == 'suggesting':
            suggesting_pct += (100 - total_pct)
        elif max_category == 'concerns':
            concerns_pct += (100 - total_pct)
        elif max_category == 'questions':
            questions_pct += (100 - total_pct)
        else:
            neutral_pct += (100 - total_pct)
    
    return {
        'supportive': {'count': supportive_count, 'percentage': supportive_pct},
        'suggesting': {'count': suggesting_count, 'percentage': suggesting_pct},
        'concerns': {'count': concerns_count, 'percentage': concerns_pct},
        'questions': {'count': asking_count, 'percentage': questions_pct},
        'neutral': {'count': error_count, 'percentage': neutral_pct}
    }

# --- Main Web Page Route (MERGED FUNCTIONALITY) ---
@app.route("/", methods=["GET", "POST"])
def home():
    print("🚀 HOME ROUTE ACCESSED!")  # Debug statement
    # Ensure CSV file has headers if it's new or empty
    if not os.path.exists(CSV_FILE) or os.path.getsize(CSV_FILE) == 0:
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["comment_id", "comment_text", "name"])

    # --- Handle FORM SUBMISSION ---
    if request.method == "POST":
        name = request.form.get("name", "Anonymous")
        comment = request.form.get("comment")
        
        # Determine the next ID
        feedbacks = []
        with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            if any(f):
                f.seek(0)
                next(reader, None) # Skip header
                feedbacks = list(reader)
        comment_id = len(feedbacks) + 1

        if comment:
            with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([comment_id, comment, name])
        
        return redirect(url_for("home"))

    # --- Handle PAGE LOAD & AI ANALYSIS ---
    total_comments = 0
    unique_stakeholders = 0
    sentiment_data = {
        "Supportive": 0, "Opposed": 0, "Suggesting an amendment": 0, 
        "Asking a question": 0, "Suggesting": 0, "Asking": 0,  # Include both forms
        "Error": 0, "Unknown": 0,
        "Connection_Error": 0, "Tunnel_Down": 0, "HTTP_Error": 0,
        "Timeout": 0, "Connection_Failed": 0, "Invalid_Response": 0
    }

    try:
        print("📂 Checking if CSV file exists...")  # Debug
        # Check if CSV file exists and has correct structure
        if os.path.exists(CSV_FILE):
            print(f"✅ CSV file found: {CSV_FILE}")  # Debug
            # Try to read and validate CSV structure
            df = pd.read_csv(CSV_FILE)
            print(f"📊 CSV loaded with {len(df)} rows")  # Debug
            
            # Ensure required columns exist
            required_columns = ['comment_id', 'comment_text', 'name']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                print(f"⚠️  CSV missing columns: {missing_columns}. Recreating CSV file...")
                # Backup existing data if any
                existing_data = []
                if not df.empty:
                    for _, row in df.iterrows():
                        comment_id = row.get('comment_id', len(existing_data) + 1)
                        comment_text = row.get('comment_text', row.get('comment', 'Unknown'))
                        name = row.get('name', 'Anonymous')
                        existing_data.append([comment_id, comment_text, name])
                
                # Recreate CSV with correct structure
                with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerow(required_columns)
                    if existing_data:
                        writer.writerows(existing_data)
                
                # Re-read the corrected CSV
                df = pd.read_csv(CSV_FILE)
            
            df.dropna(subset=['comment_text'], inplace=True)

            if not df.empty:
                total_comments = len(df)
                unique_stakeholders = df['name'].nunique() if 'name' in df.columns else total_comments
                
                print(f"📊 DataFrame loaded with {total_comments} comments. Starting AI analysis...")  # Debug
                # This is the magic part: analyze all comments
                print(f"🔍 Analyzing {total_comments} comments...")
                classifications = [classify_comment_with_ollama(c) for c in df['comment_text']]
                sentiment_counts = pd.Series(classifications).value_counts()
                
                for sentiment, count in sentiment_counts.items():
                    if sentiment in sentiment_data:
                        sentiment_data[sentiment] = int(count)
                        
                print(f"✅ Analysis complete! Results: {dict(sentiment_counts)}")
        else:
            print("ℹ️  No CSV file found. Creating empty file...")
            
    except pd.errors.ParserError as e:
        print(f"❌ CSV parsing error: {e}")
        print("🔧 Attempting to fix CSV structure...")
        # Create a new, properly formatted CSV
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["comment_id", "comment_text", "name"])
    except Exception as e:
        print(f"❌ Error during page load analysis: {e}")
        pass

    # Calculate sentiment percentages for the chart
    sentiment_percentages = calculate_sentiment_percentages(sentiment_data, total_comments)

    return render_template('index.html', 
                           total_comments=total_comments, 
                           unique_stakeholders=unique_stakeholders,
                           sentiment_data=sentiment_data,
                           sentiment_percentages=sentiment_percentages)

# --- Run the App ---
if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)

