# Quick Start Guide - Resume Upload Feature

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python app.py
```

The application will start at: `http://127.0.0.1:5000`

## Using the Resume Feature

### Step 1: Create Account / Login
1. Open `http://127.0.0.1:5000` in your browser
2. Click "Sign Up" tab
3. Enter your name, email, and password
4. Click "Sign Up" button
5. Switch to "Login" tab and login with your credentials

### Step 2: Upload Your Resume
1. After login, you'll see the dashboard
2. Look for the yellow "Upload Your Resume" section at the top
3. Click "Choose Resume" button
4. Select your resume file (PDF, DOCX, or TXT format)
5. Click "Upload & Parse" button
6. Wait for the system to process your resume

### Step 3: Review Parsed Information
After upload, you'll see:
- ✅ Parsed skills displayed as colored tags
- 📊 Years of experience detected
- 📧 Contact information extracted

### Step 4: Get Recommendations
1. Click "Get Resume-Based Recommendations" button
2. Optionally select location and minimum stipend filters
3. View personalized job matches with similarity scores
4. Click "Apply Now" links to visit job postings

### Step 5: Update Resume (Optional)
- Upload a new resume anytime to replace the old one
- New skills will be automatically extracted
- Fresh recommendations will be generated

## Testing with Sample Resume

A sample resume (`sample_resume.txt`) is included for testing:

1. Login to your account
2. Upload `sample_resume.txt`
3. The parser should detect skills like:
   - Python, JavaScript, Java, C++
   - React, Node.js, Django, Flask
   - Machine Learning, TensorFlow, PyTorch
   - AWS, Docker, Git
   - And many more!

## Manual Search (Alternative)

If you prefer not to upload a resume:
1. Scroll down to "Find Your Perfect Career Match" section
2. Select skills from the dropdown
3. Choose location and stipend preferences
4. Click "Search Opportunities"

## Troubleshooting

### Resume Upload Fails
- **Check file size**: Must be under 5MB
- **Check format**: Only PDF, DOCX, TXT allowed
- **Clear browser cache**: Try in incognito mode
- **Check console**: Open browser DevTools for error messages

### No Skills Detected
- Ensure your resume has a clear "Skills" section
- List skills explicitly (e.g., "Python", "JavaScript")
- Try the sample resume to verify the system works
- Use manual search as a fallback

### Login Issues
- Check `users.json` file exists
- Verify email and password are correct
- Try creating a new account
- Restart the Flask application

## File Structure
```
SkillMentor/
├── app.py                      # Main Flask application
├── resume_parser.py            # Resume parsing logic
├── requirements.txt            # Python dependencies
├── users.json                  # User database
├── resumes/                    # Uploaded resume storage
├── preprocessed_internshala.csv # Job dataset
├── tfidf_vectorizer.pkl        # ML model
├── skillmentor_knn_model.pkl   # ML model
├── sample_resume.txt           # Test resume
├── RESUME_FEATURE.md           # Feature documentation
└── QUICKSTART.md               # This file
```

## API Testing with cURL

### Upload Resume
```bash
curl -X POST http://127.0.0.1:5000/upload-resume \
  -F "resume=@sample_resume.txt" \
  -b "session=YOUR_SESSION_COOKIE"
```

### Get Resume Data
```bash
curl http://127.0.0.1:5000/get-resume-data \
  -b "session=YOUR_SESSION_COOKIE"
```

### Get Recommendations
```bash
curl -X POST http://127.0.0.1:5000/resume-recommendations \
  -H "Content-Type: application/json" \
  -d '{"location":"bangalore","stipend":"10000"}' \
  -b "session=YOUR_SESSION_COOKIE"
```

## Next Steps

1. **Customize Skills List**: Edit `COMMON_SKILLS` in `resume_parser.py`
2. **Add More Formats**: Extend parser to support RTF, ODT
3. **Improve Parsing**: Integrate spaCy for advanced NLP
4. **Add Analytics**: Track most common skills, popular jobs
5. **Export Feature**: Allow users to download parsed data

## Support

For questions or issues:
- Check application logs in terminal
- Review `RESUME_FEATURE.md` for detailed documentation
- Inspect browser console for JavaScript errors
- Verify all dependencies are installed correctly

Happy job hunting with SkillMentor! 🚀
