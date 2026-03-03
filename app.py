from flask import Flask, request, jsonify, render_template_string, session, redirect, url_for, send_from_directory
import pickle
import pandas as pd
import numpy as np
from flask_cors import CORS
import warnings
import json
import os
from datetime import datetime
from werkzeug.utils import secure_filename
from resume_parser import allowed_file, parse_resume
warnings.filterwarnings('ignore')

app = Flask(__name__)
app.secret_key = 'skillmentor_secret_key_2024'
app.config['UPLOAD_FOLDER'] = 'resumes'
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB limit
CORS(app)

if not os.path.exists('resumes'):
    os.makedirs('resumes')

# Global variables to store loaded models
knn_model = None
tfidf_vectorizer = None
dataset = None

# User management functions
def load_users():
    """Load users from JSON file"""
    if os.path.exists('users.json'):
        with open('users.json', 'r') as f:
            return json.load(f)
    return []

def save_users(users):
    """Save users to JSON file"""
    with open('users.json', 'w') as f:
        json.dump(users, f, indent=2)

def find_user(email):
    """Find user by email"""
    users = load_users()
    return next((user for user in users if user['email'] == email), None)

def create_user(name, email, password):
    """Create new user"""
    users = load_users()
    new_user = {
        'id': len(users) + 1,
        'name': name,
        'email': email,
        'password': password,
        'created_at': datetime.now().isoformat(),
        'resume': None
    }
    users.append(new_user)
    save_users(users)
    return new_user

def update_user_resume(user_id, resume_data):
    """Update user's resume information"""
    users = load_users()
    for user in users:
        if user['id'] == user_id:
            user['resume'] = resume_data
            break
    save_users(users)

def get_user_by_id(user_id):
    """Get user by ID"""
    users = load_users()
    return next((user for user in users if user['id'] == user_id), None)

def load_models():
    """Load the trained KNN model and TF-IDF vectorizer"""
    global knn_model, tfidf_vectorizer, dataset
    
    try:
        dataset = pd.read_csv('preprocessed_internshala.csv')
        print(f"Dataset columns: {list(dataset.columns)}")
        
        try:
            with open('tfidf_vectorizer.pkl', 'rb') as f:
                tfidf_vectorizer = pickle.load(f)
            with open('skillmentor_knn_model.pkl', 'rb') as f:
                knn_model = pickle.load(f)
        except Exception as pickle_error:
            print(f"Pickle loading failed: {pickle_error}")
            print("Creating new models from dataset...")
            create_models_from_dataset()
        
        print("Models and dataset loaded successfully!")
        
    except Exception as e:
        print(f"Error loading models: {str(e)}")
        raise e

def create_models_from_dataset():
    """Create new models from the dataset if pickle loading fails"""
    global knn_model, tfidf_vectorizer, dataset
    
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.neighbors import NearestNeighbors
    
    text_columns = [col for col in dataset.columns if dataset[col].dtype == 'object']
    if not text_columns:
        raise ValueError("No text columns found in dataset")
    
    text_features = dataset[text_columns[0]].fillna('')
    if len(text_columns) > 1:
        text_features = text_features + ' ' + dataset[text_columns[1]].fillna('')
    
    tfidf_vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
    tfidf_matrix = tfidf_vectorizer.fit_transform(text_features)
    
    knn_model = NearestNeighbors(n_neighbors=10, metric='cosine')
    knn_model.fit(tfidf_matrix)
    
    print("New models created successfully!")

@app.route('/')
def home():
    """Login/Signup page"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>SkillMentor - Login</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
            
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { 
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
                background: linear-gradient(135deg, #f8faff 0%, #f0f4ff 50%, #e8f0ff 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 24px;
                color: #1a202c;
            }
            .auth-container {
                background: white;
                border-radius: 24px;
                box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.08), 0 0 0 1px rgba(255, 255, 255, 0.05);
                overflow: hidden;
                width: 100%;
                max-width: 420px;
                border: 1px solid rgba(139, 92, 246, 0.1);
            }
            .header {
                background: linear-gradient(135deg, #8b5cf6 0%, #a855f7 50%, #c084fc 100%);
                color: white;
                padding: 40px 32px;
                text-align: center;
                position: relative;
            }
            .header::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0) 100%);
            }
            .header h1 {
                font-size: 1.875rem;
                margin-bottom: 8px;
                font-weight: 600;
                position: relative;
                z-index: 1;
            }
            .header p {
                opacity: 0.9;
                font-weight: 400;
                position: relative;
                z-index: 1;
            }
            .form-container {
                padding: 32px;
                background: white;
            }
            .tab-buttons {
                display: flex;
                margin-bottom: 24px;
                border-radius: 16px;
                overflow: hidden;
                background: #f8fafc;
                padding: 4px;
                border: 1px solid #e2e8f0;
            }
            .tab-btn {
                flex: 1;
                padding: 12px 16px;
                background: transparent;
                border: none;
                cursor: pointer;
                font-weight: 500;
                font-size: 14px;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                border-radius: 12px;
                color: #64748b;
            }
            .tab-btn.active {
                background: linear-gradient(135deg, #8b5cf6 0%, #a855f7 100%);
                color: white;
                box-shadow: 0 4px 12px rgba(139, 92, 246, 0.3);
            }
            .form-group {
                margin-bottom: 20px;
            }
            .form-group label {
                display: block;
                margin-bottom: 8px;
                color: #374151;
                font-weight: 500;
                font-size: 14px;
            }
            .form-group input {
                width: 100%;
                padding: 14px 16px;
                border: 1.5px solid #e5e7eb;
                border-radius: 12px;
                font-size: 15px;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                background: #fafbfc;
                font-family: 'Inter', sans-serif;
            }
            .form-group input:focus {
                outline: none;
                border-color: #8b5cf6;
                background: white;
                box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.1);
            }
            .btn-primary {
                background: linear-gradient(135deg, #8b5cf6 0%, #a855f7 100%);
                color: white;
                padding: 14px 24px;
                border: none;
                border-radius: 12px;
                font-size: 15px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                width: 100%;
                font-family: 'Inter', sans-serif;
            }
            .btn-primary:hover {
                transform: translateY(-1px);
                box-shadow: 0 12px 24px rgba(139, 92, 246, 0.3);
            }
            .btn-primary:active {
                transform: translateY(0);
            }
            .error { color: #dc2626; font-size: 14px; margin-top: 12px; font-weight: 500; }
            .success { color: #059669; font-size: 14px; margin-top: 12px; font-weight: 500; }
            #signup-form { display: none; }
        </style>
    </head>
    <body>
        <div class="auth-container">
            <div class="header">
                <h1>🚀 SkillMentor</h1>
                <p>Your AI Career Advisor</p>
            </div>
            
            <div class="form-container">
                <div class="tab-buttons">
                    <button class="tab-btn active" onclick="showLogin()">Login</button>
                    <button class="tab-btn" onclick="showSignup()">Sign Up</button>
                </div>
                
                <form id="login-form" onsubmit="handleLogin(event)">
                    <div class="form-group">
                        <label>Email</label>
                        <input type="email" name="email" required>
                    </div>
                    <div class="form-group">
                        <label>Password</label>
                        <input type="password" name="password" required>
                    </div>
                    <button type="submit" class="btn-primary">Login</button>
                    <div id="login-message"></div>
                </form>
                
                <form id="signup-form" onsubmit="handleSignup(event)">
                    <div class="form-group">
                        <label>Full Name</label>
                        <input type="text" name="name" required>
                    </div>
                    <div class="form-group">
                        <label>Email</label>
                        <input type="email" name="email" required>
                    </div>
                    <div class="form-group">
                        <label>Password</label>
                        <input type="password" name="password" required>
                    </div>
                    <button type="submit" class="btn-primary">Sign Up</button>
                    <div id="signup-message"></div>
                </form>
            </div>
        </div>

        <script>
            function showLogin() {
                document.getElementById('login-form').style.display = 'block';
                document.getElementById('signup-form').style.display = 'none';
                document.querySelectorAll('.tab-btn')[0].classList.add('active');
                document.querySelectorAll('.tab-btn')[1].classList.remove('active');
            }

            function showSignup() {
                document.getElementById('login-form').style.display = 'none';
                document.getElementById('signup-form').style.display = 'block';
                document.querySelectorAll('.tab-btn')[0].classList.remove('active');
                document.querySelectorAll('.tab-btn')[1].classList.add('active');
            }

            async function handleLogin(event) {
                event.preventDefault();
                const formData = new FormData(event.target);
                const data = Object.fromEntries(formData);
                
                try {
                    const response = await fetch('/login', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify(data)
                    });
                    const result = await response.json();
                    
                    if (result.success) {
                        window.location.href = '/dashboard';
                    } else {
                        document.getElementById('login-message').innerHTML = '<div class="error">' + result.message + '</div>';
                    }
                } catch (error) {
                    document.getElementById('login-message').innerHTML = '<div class="error">Login failed</div>';
                }
            }

            async function handleSignup(event) {
                event.preventDefault();
                const formData = new FormData(event.target);
                const data = Object.fromEntries(formData);
                
                try {
                    const response = await fetch('/signup', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify(data)
                    });
                    const result = await response.json();
                    
                    if (result.success) {
                        document.getElementById('signup-message').innerHTML = '<div class="success">Account created! Please login.</div>';
                        setTimeout(() => showLogin(), 1500);
                    } else {
                        document.getElementById('signup-message').innerHTML = '<div class="error">' + result.message + '</div>';
                    }
                } catch (error) {
                    document.getElementById('signup-message').innerHTML = '<div class="error">Signup failed</div>';
                }
            }
        </script>
    </body>
    </html>
    """)

@app.route('/login', methods=['POST'])
def login():
    """Handle login"""
    data = request.get_json()
    user = find_user(data['email'])
    
    if user and user['password'] == data['password']:
        session['user_id'] = user['id']
        session['user_name'] = user['name']
        return jsonify({'success': True})
    else:
        return jsonify({'success': False, 'message': 'Invalid email or password'})

@app.route('/signup', methods=['POST'])
def signup():
    """Handle signup"""
    data = request.get_json()
    
    if find_user(data['email']):
        return jsonify({'success': False, 'message': 'Email already exists'})
    
    create_user(data['name'], data['email'], data['password'])
    return jsonify({'success': True})

@app.route('/logout')
def logout():
    """Handle logout"""
    session.clear()
    return redirect(url_for('home'))

@app.route('/dashboard')
def dashboard():
    """Main dashboard with search and filters"""
    if 'user_id' not in session:
        return redirect(url_for('home'))
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>SkillMentor - Dashboard</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
            
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { 
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
                background: linear-gradient(135deg, #f8faff 0%, #f0f4ff 50%, #e8f0ff 100%);
                min-height: 100vh;
                padding: 24px;
                color: #1a202c;
            }
            .main-container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                border-radius: 24px;
                box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.08), 0 0 0 1px rgba(255, 255, 255, 0.05);
                overflow: hidden;
                border: 1px solid rgba(139, 92, 246, 0.1);
            }
            .header {
                background: linear-gradient(135deg, #8b5cf6 0%, #a855f7 50%, #c084fc 100%);
                color: white;
                padding: 24px 40px;
                display: flex;
                justify-content: space-between;
                align-items: center;
                position: relative;
            }
            .header::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0) 100%);
            }
            .header h1 {
                font-size: 1.75rem;
                font-weight: 600;
                position: relative;
                z-index: 1;
            }
            .user-info {
                display: flex;
                align-items: center;
                gap: 16px;
                position: relative;
                z-index: 1;
            }
            .logout-btn {
                background: rgba(255,255,255,0.15);
                color: white;
                border: 1px solid rgba(255,255,255,0.2);
                padding: 10px 20px;
                border-radius: 20px;
                text-decoration: none;
                font-size: 14px;
                font-weight: 500;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                backdrop-filter: blur(10px);
            }
            .logout-btn:hover {
                background: rgba(255,255,255,0.25);
                transform: translateY(-1px);
            }
            .content {
                padding: 48px;
            }
            .search-section {
                background: #fafbfc;
                padding: 32px;
                border-radius: 20px;
                margin-bottom: 32px;
                border: 1px solid #e5e7eb;
            }
            .search-row {
                display: grid;
                grid-template-columns: 2fr 1fr 1fr;
                gap: 20px;
                margin-bottom: 24px;
            }
            .form-group {
                display: flex;
                flex-direction: column;
            }
            .form-group label {
                margin-bottom: 8px;
                color: #374151;
                font-weight: 500;
                font-size: 14px;
            }
            input, select {
                padding: 14px 16px;
                border: 1.5px solid #e5e7eb;
                border-radius: 12px;
                font-size: 15px;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                background: white;
                font-family: 'Inter', sans-serif;
            }
            input:focus, select:focus {
                outline: none;
                border-color: #8b5cf6;
                box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.1);
            }
            .btn-primary {
                background: linear-gradient(135deg, #8b5cf6 0%, #a855f7 100%);
                color: white;
                padding: 14px 28px;
                border: none;
                border-radius: 12px;
                font-size: 15px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                font-family: 'Inter', sans-serif;
            }
            .btn-primary:hover {
                transform: translateY(-1px);
                box-shadow: 0 12px 24px rgba(139, 92, 246, 0.3);
            }
            .btn-secondary {
                background: #f3f4f6;
                color: #6b7280;
                padding: 14px 24px;
                border: none;
                border-radius: 12px;
                font-size: 14px;
                font-weight: 500;
                cursor: pointer;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                margin-left: 12px;
                font-family: 'Inter', sans-serif;
            }
            .btn-secondary:hover {
                background: #e5e7eb;
                transform: translateY(-1px);
            }
            .loading {
                text-align: center;
                color: #8b5cf6;
                font-weight: 500;
                margin: 24px 0;
            }
            .skeleton {
                background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
                background-size: 200% 100%;
                animation: loading 1.5s infinite;
            }
            @keyframes loading {
                0% { background-position: 200% 0; }
                100% { background-position: -200% 0; }
            }
            .skeleton-card {
                background: white;
                border: 1px solid #e5e7eb;
                border-radius: 20px;
                padding: 28px;
                margin-bottom: 20px;
            }
            .skeleton-line {
                height: 16px;
                border-radius: 8px;
                margin-bottom: 12px;
            }
            .skeleton-line.short { width: 60%; }
            .skeleton-line.medium { width: 80%; }
            .skeleton-line.long { width: 100%; }
            .toast {
                position: fixed;
                top: 20px;
                right: 20px;
                background: white;
                border: 1px solid #e5e7eb;
                border-radius: 12px;
                padding: 16px 20px;
                box-shadow: 0 10px 25px rgba(0,0,0,0.1);
                z-index: 1000;
                transform: translateX(400px);
                transition: transform 0.3s ease;
                min-width: 300px;
            }
            .toast.show { transform: translateX(0); }
            .toast.success { border-left: 4px solid #10b981; }
            .toast.error { border-left: 4px solid #ef4444; }
            .toast.info { border-left: 4px solid #3b82f6; }
            .progress-bar {
                width: 100%;
                height: 4px;
                background: #e5e7eb;
                border-radius: 2px;
                overflow: hidden;
                margin: 16px 0;
            }
            .progress-fill {
                height: 100%;
                background: linear-gradient(135deg, #8b5cf6 0%, #a855f7 100%);
                border-radius: 2px;
                transition: width 0.3s ease;
            }
            .recent-searches {
                position: relative;
            }
            .recent-dropdown {
                position: absolute;
                top: 100%;
                left: 0;
                right: 0;
                background: white;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.1);
                z-index: 100;
                max-height: 200px;
                overflow-y: auto;
                display: none;
            }
            .recent-item {
                padding: 12px 16px;
                cursor: pointer;
                border-bottom: 1px solid #f3f4f6;
                transition: background 0.2s ease;
            }
            .recent-item:hover {
                background: #f8fafc;
            }
            .recent-item:last-child {
                border-bottom: none;
            }
            .recommendation-card {
                background: white;
                border: 1px solid #e5e7eb;
                border-radius: 20px;
                padding: 28px;
                margin-bottom: 20px;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            }
            .recommendation-card:hover {
                transform: translateY(-2px);
                box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.08), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
                border-color: rgba(139, 92, 246, 0.2);
            }
            .match-score {
                background: linear-gradient(135deg, #8b5cf6 0%, #a855f7 100%);
                color: white;
                padding: 8px 16px;
                border-radius: 20px;
                font-weight: 600;
                display: inline-block;
                margin-bottom: 16px;
                font-size: 13px;
                letter-spacing: 0.025em;
            }
            .job-details {
                color: #4b5563;
                line-height: 1.7;
                font-size: 15px;
            }
            .job-details strong {
                color: #1f2937;
                font-weight: 600;
            }
            @media (max-width: 768px) {
                .search-row {
                    grid-template-columns: 1fr;
                }
                .header {
                    flex-direction: column;
                    gap: 16px;
                    text-align: center;
                    padding: 24px;
                }
                .content {
                    padding: 24px;
                }
                .search-section {
                    padding: 24px;
                }
            }
        </style>
    </head>
    <body>
        <div class="main-container">
            <div class="header">
                <h1>🚀 SkillMentor Dashboard</h1>
                <div class="user-info">
                    <span>Welcome, {{ session.user_name }}!</span>
                    <a href="/logout" class="logout-btn">Logout</a>
                </div>
            </div>
            
            <div class="content">
                <div class="resume-section" style="background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%); padding: 24px; border-radius: 20px; margin-bottom: 24px; border: 2px solid #fbbf24;">
                    <h3 style="color: #92400e; margin-bottom: 16px; font-size: 1.2em;">📄 Upload Your Resume</h3>
                    <p style="color: #78350f; margin-bottom: 16px; font-size: 14px;">Get instant personalized recommendations by uploading your resume</p>
                    
                    <div style="display: flex; gap: 12px; align-items: center; flex-wrap: wrap;">
                        <input type="file" id="resume-file" accept=".pdf,.docx,.txt" style="display: none;" onchange="handleResumeSelect()">
                        <button class="btn-primary" onclick="document.getElementById('resume-file').click()" style="background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%); width: auto;">
                            📤 Choose Resume
                        </button>
                        <span id="file-name" style="color: #92400e; font-size: 14px;"></span>
                        <button id="upload-btn" class="btn-primary" onclick="uploadResume()" style="display: none; width: auto;">
                            Upload & Parse
                        </button>
                    </div>
                    
                    <div id="resume-status" style="margin-top: 16px;"></div>
                    <div id="parsed-skills" style="margin-top: 16px;"></div>
                    
                    <button id="resume-recommend-btn" class="btn-secondary" onclick="getResumeRecommendations()" style="display: none; margin-top: 16px; background: linear-gradient(135deg, #8b5cf6 0%, #a855f7 100%); color: white;">
                        🎯 Get Resume-Based Recommendations
                    </button>
                </div>
                
                <div class="search-section">
                    <h3 style="color: #4a5568; margin-bottom: 20px; font-size: 1.3em;">🎯 Find Your Perfect Career Match</h3>
                    
                    <div class="search-row">
                        <div class="form-group recent-searches">
                            <label>Skills & Interests</label>
                            <select id="skills" onchange="savePreferences()" onfocus="showRecentSearches()">
                                <option value="">Select your skills</option>
                                <option value="python machine learning data science">Python & Machine Learning</option>
                                <option value="web development javascript react">Web Development</option>
                                <option value="digital marketing social media">Digital Marketing</option>
                                <option value="graphic design ui ux">Design & UI/UX</option>
                                <option value="java backend development">Java Development</option>
                                <option value="data analysis sql tableau">Data Analysis</option>
                                <option value="mobile app development android">Mobile Development</option>
                                <option value="content writing copywriting">Content Writing</option>
                                <option value="business analysis project management">Business Analysis</option>
                                <option value="finance accounting">Finance & Accounting</option>
                                <option value="human resources recruitment">Human Resources</option>
                                <option value="sales customer service">Sales & Customer Service</option>
                            </select>
                            <div id="recent-dropdown" class="recent-dropdown"></div>
                        </div>
                        <div class="form-group">
                            <label>Location</label>
                            <select id="location" onchange="savePreferences()">
                                <option value="">All Locations</option>
                                <option value="work from home">Work from Home</option>
                                <option value="bangalore">Bangalore</option>
                                <option value="mumbai">Mumbai</option>
                                <option value="delhi">Delhi</option>
                                <option value="pune">Pune</option>
                                <option value="hyderabad">Hyderabad</option>
                                <option value="chennai">Chennai</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label>Minimum Stipend</label>
                            <select id="stipend" onchange="savePreferences()">
                                <option value="">Any Amount</option>
                                <option value="5000">₹5,000+</option>
                                <option value="10000">₹10,000+</option>
                                <option value="15000">₹15,000+</option>
                                <option value="20000">₹20,000+</option>
                                <option value="25000">₹25,000+</option>
                            </select>
                        </div>
                    </div>
                    
                    <div style="display: flex; align-items: center;">
                        <button class="btn-primary" onclick="getRecommendations()">Search Opportunities</button>
                        <button class="btn-secondary" onclick="clearFilters()">Clear Filters</button>
                    </div>
                    
                    <div id="progress-container" style="display:none;">
                        <div class="progress-bar">
                            <div id="progress-fill" class="progress-fill" style="width: 0%"></div>
                        </div>
                        <div class="loading">🔍 Finding perfect matches for you...</div>
                    </div>
                    <div id="results"></div>
                    <div id="toast-container"></div>
                </div>
            </div>
        </div>

        <script>
            // Toast notification system
            function showToast(message, type = 'info') {
                const toast = document.createElement('div');
                toast.className = `toast ${type}`;
                toast.innerHTML = `
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <span>${type === 'success' ? '✓' : type === 'error' ? '❌' : 'ℹ️'}</span>
                        <span>${message}</span>
                    </div>
                `;
                document.body.appendChild(toast);
                setTimeout(() => toast.classList.add('show'), 100);
                setTimeout(() => {
                    toast.classList.remove('show');
                    setTimeout(() => document.body.removeChild(toast), 300);
                }, 3000);
            }

            // Auto-save preferences
            function savePreferences() {
                const preferences = {
                    skills: document.getElementById('skills').value,
                    location: document.getElementById('location').value,
                    stipend: document.getElementById('stipend').value
                };
                localStorage.setItem('skillmentor_preferences', JSON.stringify(preferences));
                showToast('Preferences saved automatically', 'success');
            }

            function loadPreferences() {
                const saved = localStorage.getItem('skillmentor_preferences');
                if (saved) {
                    const preferences = JSON.parse(saved);
                    document.getElementById('skills').value = preferences.skills || '';
                    document.getElementById('location').value = preferences.location || '';
                    document.getElementById('stipend').value = preferences.stipend || '';
                }
            }

            // Recent searches functionality
            function addToRecentSearches(skills) {
                let recent = JSON.parse(localStorage.getItem('recent_searches') || '[]');
                recent = recent.filter(item => item !== skills);
                recent.unshift(skills);
                recent = recent.slice(0, 5);
                localStorage.setItem('recent_searches', JSON.stringify(recent));
            }

            function showRecentSearches() {
                const recent = JSON.parse(localStorage.getItem('recent_searches') || '[]');
                const dropdown = document.getElementById('recent-dropdown');
                
                if (recent.length > 0) {
                    let html = '<div style="padding: 8px 12px; font-size: 12px; color: #6b7280; border-bottom: 1px solid #f3f4f6;">Recent Searches</div>';
                    recent.forEach(search => {
                        html += `<div class="recent-item" onclick="selectRecentSearch('${search}')">${search}</div>`;
                    });
                    dropdown.innerHTML = html;
                    dropdown.style.display = 'block';
                }
            }

            function selectRecentSearch(search) {
                document.getElementById('skills').value = search;
                document.getElementById('recent-dropdown').style.display = 'none';
                savePreferences();
            }

            // Hide dropdown when clicking outside
            document.addEventListener('click', function(e) {
                if (!e.target.closest('.recent-searches')) {
                    document.getElementById('recent-dropdown').style.display = 'none';
                }
            });

            // Skeleton screen generator
            function showSkeletonScreen() {
                const results = document.getElementById('results');
                let html = '';
                for (let i = 0; i < 3; i++) {
                    html += `
                        <div class="skeleton-card">
                            <div class="skeleton skeleton-line short"></div>
                            <div class="skeleton skeleton-line medium"></div>
                            <div class="skeleton skeleton-line long"></div>
                            <div class="skeleton skeleton-line medium"></div>
                        </div>
                    `;
                }
                results.innerHTML = html;
            }

            // Progress indicator
            function updateProgress(percent) {
                document.getElementById('progress-fill').style.width = percent + '%';
            }

            function clearFilters() {
                document.getElementById('skills').value = '';
                document.getElementById('location').value = '';
                document.getElementById('stipend').value = '';
                document.getElementById('results').innerHTML = '';
                localStorage.removeItem('skillmentor_preferences');
                showToast('Filters cleared', 'info');
            }

            async function getRecommendations() {
                const skills = document.getElementById('skills').value;
                const location = document.getElementById('location').value;
                const stipend = document.getElementById('stipend').value;
                const progressContainer = document.getElementById('progress-container');
                const results = document.getElementById('results');
                
                if (!skills.trim()) {
                    showToast('Please select your skills or interests', 'error');
                    return;
                }
                
                // Show progress and skeleton
                progressContainer.style.display = 'block';
                showSkeletonScreen();
                
                // Simulate progress steps
                updateProgress(20);
                addToRecentSearches(skills);
                
                try {
                    updateProgress(40);
                    
                    const response = await fetch('/recommend', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({
                            skills: skills,
                            location: location,
                            stipend: stipend,
                            num_recommendations: 10
                        })
                    });
                    
                    updateProgress(70);
                    const data = await response.json();
                    updateProgress(90);
                    
                    setTimeout(() => {
                        updateProgress(100);
                        progressContainer.style.display = 'none';
                        
                        if (data.status === 'success') {
                            let html = '<h4 style="color: #2d3748; margin: 30px 0 20px 0;">🎉 Found ' + data.recommendations.length + ' perfect matches for "' + data.user_input + '"</h4>';
                            
                            if (data.recommendations.length === 0) {
                                html += '<div style="text-align: center; color: #718096; padding: 40px;">No matches found. Try different skills or remove filters.</div>';
                            } else {
                                showToast(`Found ${data.recommendations.length} opportunities!`, 'success');
                            }
                            
                            data.recommendations.forEach((rec, index) => {
                                html += '<div class="recommendation-card">';
                                html += '<div class="match-score">#' + (index + 1) + ' • Match: ' + (rec.similarity_score * 100).toFixed(1) + '%</div>';
                                
                                html += '<div class="job-details">';
                                
                                const importantFields = ['title', 'company', 'company_name', 'location', 'stipend', 'salary', 'duration', 'start_date', 'links'];
                                const displayedFields = new Set();
                                
                                importantFields.forEach(field => {
                                    if (rec[field] && !displayedFields.has(field)) {
                                        let label = field.replace(/_/g, ' ').toUpperCase();
                                        let value = rec[field];
                                        
                                        if (field === 'links' && value.startsWith('http')) {
                                            value = '<a href="' + value + '" target="_blank" style="color: #8b5cf6; text-decoration: none; font-weight: 600;">Apply Now →</a>';
                                        }
                                        
                                        html += '<strong>' + label + ':</strong> ' + value + '<br>';
                                        displayedFields.add(field);
                                    }
                                });
                                
                                html += '</div></div>';
                            });
                            results.innerHTML = html;
                        } else {
                            showToast('Search failed: ' + data.error, 'error');
                            results.innerHTML = '<div style="color: #e53e3e; text-align: center; padding: 20px;">❌ Error: ' + data.error + '</div>';
                        }
                    }, 500);
                    
                } catch (error) {
                    progressContainer.style.display = 'none';
                    showToast('Network error occurred', 'error');
                    results.innerHTML = '<div style="color: #e53e3e; text-align: center; padding: 20px;">❌ Error: ' + error.message + '</div>';
                }
            }

            // Load preferences on page load
            window.addEventListener('load', function() {
                loadPreferences();
                checkExistingResume();
                showToast('Welcome back! Your preferences have been restored.', 'info');
            });

            // Resume handling functions
            let selectedFile = null;

            function handleResumeSelect() {
                const fileInput = document.getElementById('resume-file');
                selectedFile = fileInput.files[0];
                if (selectedFile) {
                    const fileName = selectedFile.name;
                    const fileSize = (selectedFile.size / 1024 / 1024).toFixed(2);
                    document.getElementById('file-name').textContent = `${fileName} (${fileSize} MB)`;
                    document.getElementById('upload-btn').style.display = 'inline-block';
                }
            }

            async function uploadResume() {
                if (!selectedFile) {
                    showToast('Please select a file first', 'error');
                    return;
                }

                const formData = new FormData();
                formData.append('resume', selectedFile);

                try {
                    document.getElementById('resume-status').innerHTML = '<div class="loading">🔄 Uploading and parsing resume...</div>';
                    
                    const response = await fetch('/upload-resume', {
                        method: 'POST',
                        body: formData
                    });
                    
                    const result = await response.json();
                    
                    if (result.success) {
                        showToast('Resume uploaded successfully!', 'success');
                        displayParsedSkills(result.data);
                        document.getElementById('resume-recommend-btn').style.display = 'inline-block';
                        document.getElementById('upload-btn').style.display = 'none';
                    } else {
                        showToast(result.message, 'error');
                        document.getElementById('resume-status').innerHTML = `<div class="error">${result.message}</div>`;
                    }
                } catch (error) {
                    showToast('Upload failed', 'error');
                    document.getElementById('resume-status').innerHTML = '<div class="error">Upload failed. Please try again.</div>';
                }
            }

            function displayParsedSkills(data) {
                let html = '<div style="background: white; padding: 16px; border-radius: 12px; border: 1px solid #e5e7eb;">';
                html += '<strong style="color: #1f2937;">✅ Parsed Information:</strong><br>';
                
                if (data.parsed_skills && data.parsed_skills.length > 0) {
                    html += '<div style="margin-top: 8px;"><strong>Skills:</strong> ';
                    data.parsed_skills.forEach(skill => {
                        html += `<span style="background: #e0e7ff; color: #4338ca; padding: 4px 12px; border-radius: 12px; margin: 4px; display: inline-block; font-size: 13px;">${skill}</span>`;
                    });
                    html += '</div>';
                } else {
                    html += '<div style="margin-top: 8px; color: #6b7280;">No skills detected. You can still use manual search.</div>';
                }
                
                if (data.experience_years > 0) {
                    html += `<div style="margin-top: 8px;"><strong>Experience:</strong> ${data.experience_years} years</div>`;
                }
                
                html += '</div>';
                document.getElementById('parsed-skills').innerHTML = html;
            }

            async function checkExistingResume() {
                try {
                    const response = await fetch('/get-resume-data');
                    const result = await response.json();
                    
                    if (result.success && result.data) {
                        document.getElementById('file-name').textContent = `Current: ${result.data.filename}`;
                        displayParsedSkills(result.data);
                        document.getElementById('resume-recommend-btn').style.display = 'inline-block';
                    }
                } catch (error) {
                    console.log('No existing resume found');
                }
            }

            async function getResumeRecommendations() {
                const location = document.getElementById('location').value;
                const stipend = document.getElementById('stipend').value;
                const progressContainer = document.getElementById('progress-container');
                const results = document.getElementById('results');
                
                progressContainer.style.display = 'block';
                showSkeletonScreen();
                updateProgress(20);
                
                try {
                    updateProgress(40);
                    
                    const response = await fetch('/resume-recommendations', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({
                            location: location,
                            stipend: stipend,
                            num_recommendations: 10
                        })
                    });
                    
                    updateProgress(70);
                    const data = await response.json();
                    updateProgress(90);
                    
                    setTimeout(() => {
                        updateProgress(100);
                        progressContainer.style.display = 'none';
                        
                        if (data.status === 'success') {
                            let html = '<h4 style="color: #2d3748; margin: 30px 0 20px 0;">🎉 Found ' + data.recommendations.length + ' matches based on your resume!</h4>';
                            
                            if (data.recommendations.length === 0) {
                                html += '<div style="text-align: center; color: #718096; padding: 40px;">No matches found. Try removing filters.</div>';
                            } else {
                                showToast(`Found ${data.recommendations.length} opportunities!`, 'success');
                            }
                            
                            data.recommendations.forEach((rec, index) => {
                                html += '<div class="recommendation-card">';
                                html += '<div class="match-score">#' + (index + 1) + ' • Match: ' + (rec.similarity_score * 100).toFixed(1) + '%</div>';
                                html += '<div class="job-details">';
                                
                                const importantFields = ['title', 'company', 'company_name', 'location', 'stipend', 'salary', 'duration', 'start_date', 'links'];
                                const displayedFields = new Set();
                                
                                importantFields.forEach(field => {
                                    if (rec[field] && !displayedFields.has(field)) {
                                        let label = field.replace(/_/g, ' ').toUpperCase();
                                        let value = rec[field];
                                        
                                        if (field === 'links' && value.startsWith('http')) {
                                            value = '<a href="' + value + '" target="_blank" style="color: #8b5cf6; text-decoration: none; font-weight: 600;">Apply Now →</a>';
                                        }
                                        
                                        html += '<strong>' + label + ':</strong> ' + value + '<br>';
                                        displayedFields.add(field);
                                    }
                                });
                                
                                html += '</div></div>';
                            });
                            results.innerHTML = html;
                        } else {
                            showToast('Search failed: ' + data.error, 'error');
                            results.innerHTML = '<div style="color: #e53e3e; text-align: center; padding: 20px;">❌ Error: ' + data.error + '</div>';
                        }
                    }, 500);
                    
                } catch (error) {
                    progressContainer.style.display = 'none';
                    showToast('Network error occurred', 'error');
                    results.innerHTML = '<div style="color: #e53e3e; text-align: center; padding: 20px;">❌ Error: ' + error.message + '</div>';
                }
            }
        </script>
    </body>
    </html>
    """)

@app.route('/recommend', methods=['POST'])
def recommend():
    """Get career recommendations with filters"""
    try:
        data = request.get_json()
        if not data or 'skills' not in data:
            return jsonify({'error': 'Please provide skills in the request body'}), 400
        
        user_skills = data['skills']
        location_filter = data.get('location', '').lower()
        stipend_filter = data.get('stipend', '')
        num_recommendations = data.get('num_recommendations', 5)
        
        # Transform user input using TF-IDF vectorizer
        user_vector = tfidf_vectorizer.transform([user_skills])
        
        # Get more recommendations to filter from
        distances, indices = knn_model.kneighbors(user_vector, n_neighbors=min(50, len(dataset)))
        
        # Filter recommendations
        recommendations = []
        columns = list(dataset.columns)
        
        for i, idx in enumerate(indices[0]):
            row = dataset.iloc[idx]
            
            # Apply location filter
            if location_filter:
                location_col = None
                for col in columns:
                    if 'location' in col.lower():
                        location_col = col
                        break
                
                if location_col and location_filter not in str(row[location_col]).lower():
                    continue
            
            # Apply stipend filter
            if stipend_filter:
                stipend_col = None
                for col in columns:
                    if 'stipend' in col.lower() and 'amount' in col.lower():
                        stipend_col = col
                        break
                
                if stipend_col:
                    try:
                        stipend_value = float(row[stipend_col])
                        if stipend_value < float(stipend_filter):
                            continue
                    except:
                        pass
            
            recommendation = {
                'similarity_score': round(1 - distances[0][i], 3)
            }
            
            # Define columns to exclude (technical/internal data)
            exclude_columns = ['ago', 'day', 'digital', 'marketing', 'home', 'work', 'text_data', 'stipend_scaled']
            
            # Add only user-relevant, non-empty columns
            for col in columns:
                value = row[col]
                col_lower = col.lower().replace(' ', '_').replace('-', '_')
                
                # Skip technical columns and empty values
                if (col_lower not in exclude_columns and 
                    pd.notna(value) and 
                    str(value).strip() not in ['', '0', '0.0', 'nan', 'NaN', 'null'] and
                    not str(value).replace('.', '').replace('0', '').strip() == ''):
                    recommendation[col_lower] = str(value).strip()
            
            recommendations.append(recommendation)
            
            if len(recommendations) >= num_recommendations:
                break
        
        return jsonify({
            'status': 'success',
            'user_input': user_skills,
            'recommendations': recommendations
        })
        
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

@app.route('/upload-resume', methods=['POST'])
def upload_resume():
    """Handle resume upload and parsing"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
    
    if 'resume' not in request.files:
        return jsonify({'success': False, 'message': 'No file uploaded'}), 400
    
    file = request.files['resume']
    if file.filename == '':
        return jsonify({'success': False, 'message': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'success': False, 'message': 'Invalid file type. Use PDF, DOCX, or TXT'}), 400
    
    try:
        filename = secure_filename(f"user_{session['user_id']}_{file.filename}")
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        parsed_data = parse_resume(filepath)
        
        resume_data = {
            'filename': filename,
            'upload_date': datetime.now().isoformat(),
            'parsed_skills': parsed_data['skills'],
            'experience_years': parsed_data['experience_years'],
            'email': parsed_data['email'],
            'phone': parsed_data['phone']
        }
        
        update_user_resume(session['user_id'], resume_data)
        
        return jsonify({
            'success': True,
            'message': 'Resume uploaded successfully',
            'data': resume_data
        })
    
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error processing resume: {str(e)}'}), 500

@app.route('/get-resume-data', methods=['GET'])
def get_resume_data():
    """Get user's resume data"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
    
    user = get_user_by_id(session['user_id'])
    if user and user.get('resume'):
        return jsonify({'success': True, 'data': user['resume']})
    return jsonify({'success': False, 'message': 'No resume found'})

@app.route('/resume-recommendations', methods=['POST'])
def resume_recommendations():
    """Get recommendations based on resume"""
    if 'user_id' not in session:
        return jsonify({'error': 'Please login first'}), 401
    
    user = get_user_by_id(session['user_id'])
    if not user or not user.get('resume'):
        return jsonify({'error': 'Please upload a resume first'}), 400
    
    try:
        skills = user['resume'].get('parsed_skills', [])
        if not skills:
            return jsonify({'error': 'No skills found in resume'}), 400
        
        skills_text = ' '.join(skills)
        data = request.get_json() or {}
        location_filter = data.get('location', '').lower()
        stipend_filter = data.get('stipend', '')
        num_recommendations = data.get('num_recommendations', 10)
        
        user_vector = tfidf_vectorizer.transform([skills_text])
        distances, indices = knn_model.kneighbors(user_vector, n_neighbors=min(50, len(dataset)))
        
        recommendations = []
        columns = list(dataset.columns)
        
        for i, idx in enumerate(indices[0]):
            row = dataset.iloc[idx]
            
            if location_filter:
                location_col = next((col for col in columns if 'location' in col.lower()), None)
                if location_col and location_filter not in str(row[location_col]).lower():
                    continue
            
            if stipend_filter:
                stipend_col = next((col for col in columns if 'stipend' in col.lower() and 'amount' in col.lower()), None)
                if stipend_col:
                    try:
                        if float(row[stipend_col]) < float(stipend_filter):
                            continue
                    except:
                        pass
            
            recommendation = {'similarity_score': round(1 - distances[0][i], 3)}
            exclude_columns = ['ago', 'day', 'digital', 'marketing', 'home', 'work', 'text_data', 'stipend_scaled']
            
            for col in columns:
                value = row[col]
                col_lower = col.lower().replace(' ', '_').replace('-', '_')
                if (col_lower not in exclude_columns and pd.notna(value) and 
                    str(value).strip() not in ['', '0', '0.0', 'nan', 'NaN', 'null']):
                    recommendation[col_lower] = str(value).strip()
            
            recommendations.append(recommendation)
            if len(recommendations) >= num_recommendations:
                break
        
        return jsonify({
            'status': 'success',
            'user_input': skills_text,
            'recommendations': recommendations
        })
    
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'models_loaded': knn_model is not None and tfidf_vectorizer is not None
    })

if __name__ == '__main__':
    load_models()
    app.run(host='127.0.0.1', port=5000, debug=True)