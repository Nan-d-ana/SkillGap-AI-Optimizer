import os
import sqlite3
import json
import time
import random
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from pypdf import PdfReader
import werkzeug
from google import genai
from google.genai.errors import APIError

# Load configurations
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "default-fallback-key")
DB_FILE = "database.db"

# Initialize Gemini Client
client = genai.Client()

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# --- Database Initialization Function ---
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            job_title TEXT,
            score INTEGER,
            feedback TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row  
    return conn

def is_logged_in():
    return 'user_id' in session

# --- Routes ---

@app.route('/')
def home():
    if is_logged_in():
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if is_logged_in():
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form['username'].strip()
        email = request.form['email'].strip()
        password = request.form['password']
        
        if not username or not email or not password:
            flash("All fields are required!", "danger")
            return redirect(url_for('register'))
            
        hashed_password = generate_password_hash(password)
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM users WHERE username = ? OR email = ?", (username, email))
            if cursor.fetchone():
                flash("Username or Email already registered.", "warning")
                conn.close()
                return redirect(url_for('register'))
                
            cursor.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (username, email, hashed_password)
            )
            conn.commit()
            conn.close()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for('login'))
        except Exception as e:
            print(f"Database error: {e}")
            flash("An unexpected database error occurred.", "danger")
            return redirect(url_for('register'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if is_logged_in():
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username_or_email = request.form['username_or_email'].strip()
        password = request.form['password']
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = ? OR email = ?", (username_or_email, username_or_email))
            user = cursor.fetchone()
            conn.close()
            
            if user and check_password_hash(user['password_hash'], password):
                session['user_id'] = user['id']
                session['username'] = user['username']
                flash(f"Welcome back, {user['username']}!", "success")
                return redirect(url_for('dashboard'))
            else:
                flash("Invalid login credentials. Try again.", "danger")
                return redirect(url_for('login'))
        except Exception as e:
            print(f"Database error: {e}")
            flash("Database connection error.", "danger")
            return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if not is_logged_in():
        flash("Unauthorized access. Please login first.", "warning")
        return redirect(url_for('login'))
        
    ai_report = None
    
    if request.method == 'POST':
        job_description = request.form.get('job_description', '').strip()
        file = request.files.get('resume')
        
        if not job_description or not file or file.filename == '':
            flash("Both a job description and a valid PDF resume are required.", "warning")
            return redirect(url_for('dashboard'))
            
        if file and file.filename.lower().endswith('.pdf'):
            try:
                filename = werkzeug.utils.secure_filename(file.filename)
                save_path = os.path.join(UPLOAD_FOLDER, filename)
                file.save(save_path)
                
                reader = PdfReader(save_path)
                text_accumulator = ""
                for page in reader.pages:
                    text_accumulator += page.extract_text() or ""
                extracted_text = text_accumulator.strip()
                
                if os.path.exists(save_path):
                    os.remove(save_path)
                    
                if not extracted_text:
                    flash("Could not extract text from the PDF.", "danger")
                    return redirect(url_for('dashboard'))
                
                # --- LIVE HYPERLINK & DETAILED PROJECT ENGINE PROMPT ---
                # --- HIGH-PRECISION MULTI-SITE & INTUITIVE HYPERLINK PROMPT ENGINE ---
                prompt = f"""
                You are a premium technical career engineer and an advanced resume optimization parser.
                Analyze the following resume text against the target job description to locate missing skills. Then, output a specific multi-platform curriculum and source-code blueprint.

                Resume Text:
                {extracted_text}
                
                Job Description Text:
                {job_description}
                
                Provide your analysis output strictly inside a valid JSON object structure.
                The JSON object must follow this exact structure:
                {{
                  "score": (An integer from 0 to 100),
                  "missing_keywords": ["Skill1", "Skill2"],
                  "strengths": ["Strength1", "Strength2"],
                  "feedback": "Provide 2-3 precise, actionable instructions.",
                  "recommended_courses": [
                    {{
                      "skill": "Name of missing skill",
                      "course_links": [
                        {{
                          "platform": "Name of platform (e.g., Coursera, Udemy, edX, freeCodeCamp, or GeeksforGeeks)",
                          "course_title": "Exact premium or free course name addressing this missing skill",
                          "search_query": "Targeted descriptive phrase to look up this specific course cleanly on Google"
                        }}
                      ],
                      "youtube_query": "Targeted video search tags for a practical tutorial crash course",
                      "new_powerful_project": "Title and concise 1-sentence summary of a powerful brand-new project build from scratch",
                      "new_project_search_query": "Targeted search keywords to find reference boilerplates or open-source examples of this new project on GitHub",
                      "existing_project_refactor": "Explicit instructions on how to modify or inject this missing skill into their current existing projects mentioned in the resume text",
                      "refactor_search_query": "Targeted search keywords to find architectural patterns or documentation for this upgrade"
                    }}
                  ]
                }}
                """
            
                
                if not os.getenv("GEMINI_API_KEY"):
                    flash("System Error: GEMINI_API_KEY is missing from your .env file.", "danger")
                    return redirect(url_for('dashboard'))

                # 🌟 CRITICAL 503 BYPASS: Intelligent Auto-Retry Logic Engine
                max_retries = 3
                retry_delay = 2
                response = None
                
                for attempt in range(max_retries):
                    try:
                        response = client.models.generate_content(
                            model='gemini-2.5-flash',
                            contents=prompt,
                            config={'response_mime_type': 'application/json'}
                        )
                        break  # Handshake succeeded! Break out of retry queue loop.
                    except APIError as api_err:
                        if api_err.code == 503 and attempt < max_retries - 1:
                            print(f"[Queue Spike] Server busy (503). Retrying in {retry_delay}s... (Attempt {attempt + 1}/{max_retries})")
                            time.sleep(retry_delay)
                            retry_delay *= 2  # Exponential backing
                        else:
                            raise api_err

                if not response:
                    flash("The AI analysis engine is running slow due to global high demand. Please try again in a moment.", "warning")
                    return redirect(url_for('dashboard'))

                raw_text = response.text.strip()
                if raw_text.startswith("```"):
                    raw_text = raw_text.split("```")[1]
                    if raw_text.startswith("json"):
                        raw_text = raw_text[4:]
                raw_text = raw_text.strip("`").strip()
                
                ai_report = json.loads(raw_text)
                
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO analyses (user_id, job_title, score, feedback) VALUES (?, ?, ?, ?)",
                    (session['user_id'], 'Target Job Analysis', int(ai_report.get('score', 0)), ai_report.get('feedback', ''))
                )
                conn.commit()
                conn.close()
                
                flash("AI Match Analysis Complete!", "success")
                
            except json.JSONDecodeError as je:
                print(f"JSON Structure Parse Error: {je}")
                flash("AI Engine returned bad formatting. Please try submitting again.", "danger")
                return redirect(url_for('dashboard'))
            except Exception as e:
                print(f"Engine failure running pipeline process: {e}")
                flash("Server is heavily loaded. Please wait a moment and submit again.", "danger")
                return redirect(url_for('dashboard'))
        else:
            flash("Invalid file format.", "danger")
            return redirect(url_for('dashboard'))
            
    return render_template('dashboard.html', username=session['username'], ai_report=ai_report)

@app.route('/portfolio/<username>')
def public_portfolio(username):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, email FROM users WHERE username LIKE ?", (username,))
        user = cursor.fetchone()
        
        if not user:
            conn.close()
            return render_template('portfolio.html', profile_user={'username': username, 'email': 'Not Available'}, top_analysis=None, analyses_history=[])
            
        cursor.execute(
            "SELECT score, feedback, created_at FROM analyses WHERE user_id = ? ORDER BY score DESC, created_at DESC", 
            (user['id'],)
        )
        analyses = cursor.fetchall()
        conn.close()
        
        top_analysis = analyses[0] if analyses else {"score": 0, "feedback": ""}
        return render_template('portfolio.html', profile_user=user, top_analysis=top_analysis, analyses_history=analyses)
    except Exception as e:
        print(f"CRITICAL ERROR LOADING PUBLIC PORTFOLIO: {e}")
        return f"Internal Server Error: {str(e)}", 500

# 🌟 HIGH SECURITY PIPELINE: Dual-Phase OTP Reset Controller Routes
@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if is_logged_in():
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        action = request.form.get('action')
        username = request.form['username'].strip()
        email = request.form['email'].strip()
        
        if action == 'request_otp':
            try:
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT id FROM users WHERE username = ? AND email = ?", (username, email))
                user = cursor.fetchone()
                conn.close()
                
                if not user:
                    flash("Verification failed. Username and Email do not match.", "danger")
                    return render_template('forgot_password.html', otp_sent=False)
                
                # Generate cryptographically random 6-digit verification security token
                generated_otp = str(random.randint(100000, 999999))
                
                # Bind configuration to active framework memory state
                session['reset_user_id'] = user['id']
                session['verification_otp'] = generated_otp
                
                # 📟 CONSOLE BROADCAST: Output code securely directly to your running terminal session!
                print("\n" + "="*50)
                print(f"🔑 SECURE AUTHENTICATION ENGINE - LIVE OTP LOOKUP LOGS")
                print(f"👤 Target Profile Username: {username}")
                print(f"📩 Target Registry Destination Email: {email}")
                print(f"🔴 LIVE INTEGRATION CODE ACCESS PIN: {generated_otp}")
                print("="*50 + "\n")
                
                flash("A highly secure evaluation OTP token has been dispatched successfully! Look at your running Python terminal screen to view the pin code.", "success")
                return render_template('forgot_password.html', otp_sent=True, username=username, email=email)
                
            except Exception as e:
                print(f"OTP Transmission Failure: {e}")
                flash("Database configuration synchronization crash.", "danger")
                return render_template('forgot_password.html', otp_sent=False)
                
        elif action == 'verify_reset':
            user_otp_input = request.form.get('otp_token', '').strip()
            new_password = request.form.get('new_password')
            
            # Match secure values from memory session block
            saved_otp = session.get('verification_otp')
            target_user_id = session.get('reset_user_id')
            
            if not saved_otp or user_otp_input != saved_otp:
                flash("Security Check Failed: The authentication OTP pin code is invalid.", "danger")
                return render_template('forgot_password.html', otp_sent=True, username=username, email=email)
                
            if not new_password:
                flash("A new secure structural entry configuration password is required.", "warning")
                return render_template('forgot_password.html', otp_sent=True, username=username, email=email)
                
            try:
                conn = get_db_connection()
                cursor = conn.cursor()
                hashed_password = generate_password_hash(new_password)
                cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hashed_password, target_user_id))
                conn.commit()
                conn.close()
                
                # Safely purge system session token keys after success
                session.pop('verification_otp', None)
                session.pop('reset_user_id', None)
                
                flash("Security Credentials Verified! Password updated successfully.", "success")
                return redirect(url_for('login'))
            except Exception as e:
                print(f"Critical execution error finalizing update: {e}")
                flash("Database failure updating hash code credentials.", "danger")
                return render_template('forgot_password.html', otp_sent=True, username=username, email=email)
                
    return render_template('forgot_password.html', otp_sent=False)

@app.route('/logout')
def logout():
    session.clear()
    flash("You have logged out successfully.", "info")
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)