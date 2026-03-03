# Installation & Testing Checklist

## ✅ Pre-Installation Checklist

- [ ] Python 3.7+ installed
- [ ] pip package manager available
- [ ] Virtual environment tool (optional but recommended)
- [ ] Text editor or IDE ready
- [ ] Web browser (Chrome, Firefox, Edge, Safari)
- [ ] Terminal/Command Prompt access

---

## 📦 Installation Steps

### Step 1: Verify Python Installation
```bash
python --version
# Should show Python 3.7 or higher
```

### Step 2: Navigate to Project Directory
```bash
cd c:\Users\ubend\OneDrive\Desktop\PP\SkillMentor
```

### Step 3: Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 4: Install Dependencies
```bash
pip install -r requirements.txt
```

**Expected packages:**
- [x] flask==2.3.3
- [x] flask-cors==4.0.0
- [x] pandas==2.0.3
- [x] numpy==1.24.3
- [x] scikit-learn==1.3.0
- [x] PyPDF2==3.0.1
- [x] python-docx==0.8.11
- [x] werkzeug==2.3.7

### Step 5: Verify File Structure
```bash
dir  # Windows
ls   # macOS/Linux
```

**Required files:**
- [x] app.py
- [x] resume_parser.py
- [x] requirements.txt
- [x] preprocessed_internshala.csv
- [x] tfidf_vectorizer.pkl
- [x] skillmentor_knn_model.pkl
- [x] resumes/ (directory)
- [x] users.json (will be created on first signup)

### Step 6: Run the Application
```bash
python app.py
```

**Expected output:**
```
Dataset columns: [...]
Models and dataset loaded successfully!
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

### Step 7: Open in Browser
```
http://127.0.0.1:5000
```

---

## 🧪 Testing Checklist

### A. Authentication Testing

#### Test 1: User Signup
- [ ] Navigate to http://127.0.0.1:5000
- [ ] Click "Sign Up" tab
- [ ] Enter name: "Test User"
- [ ] Enter email: "test@example.com"
- [ ] Enter password: "test123"
- [ ] Click "Sign Up" button
- [ ] Verify success message appears
- [ ] Verify redirected to login

#### Test 2: User Login
- [ ] Enter email: "test@example.com"
- [ ] Enter password: "test123"
- [ ] Click "Login" button
- [ ] Verify redirected to dashboard
- [ ] Verify welcome message shows "Welcome, Test User!"

#### Test 3: Session Persistence
- [ ] Refresh the page
- [ ] Verify still logged in
- [ ] Verify dashboard still accessible

#### Test 4: Logout
- [ ] Click "Logout" button
- [ ] Verify redirected to login page
- [ ] Try accessing /dashboard directly
- [ ] Verify redirected back to login

---

### B. Resume Upload Testing

#### Test 5: Upload TXT Resume
- [ ] Login to account
- [ ] Click "Choose Resume" button
- [ ] Select `sample_resume.txt`
- [ ] Verify filename appears
- [ ] Click "Upload & Parse" button
- [ ] Wait for processing (should be < 3 seconds)
- [ ] Verify success message
- [ ] Verify skills displayed as colored tags
- [ ] Verify experience years shown
- [ ] Verify "Get Resume-Based Recommendations" button appears

**Expected Skills from sample_resume.txt:**
- Python, JavaScript, Java, C++
- React, Node.js, Express, Django, Flask
- Machine Learning, Deep Learning, TensorFlow, PyTorch
- SQL, MongoDB, PostgreSQL
- AWS, Docker, Git
- And more...

#### Test 6: Upload PDF Resume (if available)
- [ ] Prepare a PDF resume
- [ ] Click "Choose Resume" button
- [ ] Select PDF file
- [ ] Click "Upload & Parse"
- [ ] Verify successful parsing
- [ ] Verify skills extracted

#### Test 7: Upload DOCX Resume (if available)
- [ ] Prepare a DOCX resume
- [ ] Click "Choose Resume" button
- [ ] Select DOCX file
- [ ] Click "Upload & Parse"
- [ ] Verify successful parsing
- [ ] Verify skills extracted

#### Test 8: Invalid File Type
- [ ] Try uploading a .jpg or .png file
- [ ] Verify error message: "Invalid file type"
- [ ] Verify upload rejected

#### Test 9: Large File
- [ ] Try uploading a file > 5MB
- [ ] Verify error message about file size
- [ ] Verify upload rejected

#### Test 10: Replace Resume
- [ ] Upload first resume
- [ ] Upload different resume
- [ ] Verify new skills replace old ones
- [ ] Verify filename updated

---

### C. Resume-Based Recommendations Testing

#### Test 11: Basic Recommendations
- [ ] Upload resume with skills
- [ ] Click "Get Resume-Based Recommendations"
- [ ] Wait for results (should be < 5 seconds)
- [ ] Verify job cards appear
- [ ] Verify match percentages shown
- [ ] Verify job details displayed (title, company, location, etc.)
- [ ] Verify "Apply Now" links work

#### Test 12: Location Filter
- [ ] Upload resume
- [ ] Select location: "Bangalore"
- [ ] Click "Get Resume-Based Recommendations"
- [ ] Verify results filtered by location
- [ ] Verify only Bangalore jobs shown

#### Test 13: Stipend Filter
- [ ] Upload resume
- [ ] Select minimum stipend: "₹10,000+"
- [ ] Click "Get Resume-Based Recommendations"
- [ ] Verify results filtered by stipend
- [ ] Verify all jobs meet minimum stipend

#### Test 14: Combined Filters
- [ ] Upload resume
- [ ] Select location: "Work from Home"
- [ ] Select stipend: "₹15,000+"
- [ ] Click "Get Resume-Based Recommendations"
- [ ] Verify both filters applied
- [ ] Verify results match criteria

#### Test 15: No Results Scenario
- [ ] Upload resume
- [ ] Select very restrictive filters
- [ ] Click "Get Resume-Based Recommendations"
- [ ] Verify "No matches found" message
- [ ] Verify suggestion to adjust filters

---

### D. Manual Search Testing

#### Test 16: Manual Skill Search
- [ ] Scroll to "Find Your Perfect Career Match"
- [ ] Select skills: "Python & Machine Learning"
- [ ] Click "Search Opportunities"
- [ ] Verify results appear
- [ ] Verify match scores shown

#### Test 17: Clear Filters
- [ ] Set location and stipend filters
- [ ] Click "Clear Filters" button
- [ ] Verify all dropdowns reset
- [ ] Verify results cleared

#### Test 18: Recent Searches
- [ ] Perform a search
- [ ] Click on skills dropdown again
- [ ] Verify recent search appears
- [ ] Click recent search
- [ ] Verify auto-filled

---

### E. UI/UX Testing

#### Test 19: Responsive Design
- [ ] Resize browser window to mobile size
- [ ] Verify layout adapts
- [ ] Verify buttons still clickable
- [ ] Verify text readable

#### Test 20: Toast Notifications
- [ ] Perform various actions
- [ ] Verify toast notifications appear
- [ ] Verify auto-dismiss after 3 seconds
- [ ] Verify different colors (success=green, error=red, info=blue)

#### Test 21: Loading States
- [ ] Click search/recommend buttons
- [ ] Verify skeleton screens appear
- [ ] Verify progress bar animates
- [ ] Verify loading messages shown

#### Test 22: Hover Effects
- [ ] Hover over buttons
- [ ] Verify hover animations work
- [ ] Hover over job cards
- [ ] Verify card elevation changes

---

### F. Error Handling Testing

#### Test 23: No Resume Uploaded
- [ ] Login without uploading resume
- [ ] Click "Get Resume-Based Recommendations"
- [ ] Verify error message: "Please upload a resume first"

#### Test 24: Empty Skills
- [ ] Try manual search without selecting skills
- [ ] Verify error message: "Please select your skills"

#### Test 25: Network Error Simulation
- [ ] Stop Flask server
- [ ] Try uploading resume
- [ ] Verify error message shown
- [ ] Restart server
- [ ] Verify functionality restored

#### Test 26: Corrupted File
- [ ] Create empty .txt file
- [ ] Upload as resume
- [ ] Verify graceful handling
- [ ] Verify error message or "No skills detected"

---

### G. Data Persistence Testing

#### Test 27: Resume Data Persistence
- [ ] Upload resume
- [ ] Logout
- [ ] Login again
- [ ] Verify resume data still shown
- [ ] Verify filename displayed
- [ ] Verify skills still visible

#### Test 28: User Preferences
- [ ] Set location and stipend preferences
- [ ] Perform search
- [ ] Refresh page
- [ ] Verify preferences saved (localStorage)
- [ ] Verify dropdowns pre-filled

#### Test 29: Multiple Users
- [ ] Create User A, upload resume
- [ ] Logout
- [ ] Create User B, upload different resume
- [ ] Verify User B sees their resume only
- [ ] Login as User A
- [ ] Verify User A sees their original resume

---

### H. Performance Testing

#### Test 30: Upload Speed
- [ ] Upload 1MB resume
- [ ] Measure time (should be < 2 seconds)
- [ ] Verify acceptable performance

#### Test 31: Parsing Speed
- [ ] Upload resume with many skills
- [ ] Measure parsing time (should be < 3 seconds)
- [ ] Verify acceptable performance

#### Test 32: Recommendation Speed
- [ ] Request 10 recommendations
- [ ] Measure time (should be < 5 seconds)
- [ ] Verify acceptable performance

#### Test 33: Concurrent Users
- [ ] Open 2-3 browser tabs
- [ ] Login different users in each
- [ ] Upload resumes simultaneously
- [ ] Verify no conflicts
- [ ] Verify each user's data isolated

---

### I. Security Testing

#### Test 34: SQL Injection (N/A - using JSON)
- [ ] Try entering SQL in form fields
- [ ] Verify no database errors
- [ ] Verify input sanitized

#### Test 35: XSS Prevention
- [ ] Try entering `<script>alert('XSS')</script>` in name field
- [ ] Verify script not executed
- [ ] Verify input escaped

#### Test 36: File Path Traversal
- [ ] Try uploading file with name: `../../etc/passwd`
- [ ] Verify secure_filename() sanitizes
- [ ] Verify file saved safely

#### Test 37: Unauthorized Access
- [ ] Logout
- [ ] Try accessing /upload-resume directly
- [ ] Verify 401 Unauthorized response
- [ ] Try accessing /get-resume-data
- [ ] Verify 401 Unauthorized response

---

### J. Integration Testing

#### Test 38: End-to-End Flow
- [ ] Create new account
- [ ] Upload resume
- [ ] Get recommendations
- [ ] Apply filters
- [ ] Click "Apply Now" link
- [ ] Verify entire flow works seamlessly

#### Test 39: Resume → Manual Search
- [ ] Upload resume
- [ ] Get resume recommendations
- [ ] Switch to manual search
- [ ] Verify both methods work
- [ ] Verify no conflicts

#### Test 40: Multiple Sessions
- [ ] Login on Chrome
- [ ] Login on Firefox (same user)
- [ ] Upload resume on Chrome
- [ ] Refresh Firefox
- [ ] Verify resume appears on Firefox

---

## 📊 Test Results Summary

### Pass/Fail Tracking
```
Total Tests: 40
Passed: ___
Failed: ___
Skipped: ___
Pass Rate: ___%
```

### Critical Issues Found
```
1. _______________________________________________
2. _______________________________________________
3. _______________________________________________
```

### Minor Issues Found
```
1. _______________________________________________
2. _______________________________________________
3. _______________________________________________
```

---

## 🐛 Common Issues & Solutions

### Issue 1: "Module not found" error
**Solution:**
```bash
pip install -r requirements.txt
```

### Issue 2: "Port already in use"
**Solution:**
```bash
# Kill process on port 5000
# Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# macOS/Linux:
lsof -ti:5000 | xargs kill -9
```

### Issue 3: "Models not loading"
**Solution:**
- Verify .pkl files exist
- Check file permissions
- Re-download models if corrupted

### Issue 4: "Resume not parsing"
**Solution:**
- Check file format (PDF, DOCX, TXT only)
- Verify file not corrupted
- Try sample_resume.txt first
- Check console for errors

### Issue 5: "No skills detected"
**Solution:**
- Ensure resume has clear "Skills" section
- List skills explicitly
- Use common skill names
- Try manual search as fallback

---

## ✅ Final Verification

Before considering installation complete:

- [ ] All dependencies installed
- [ ] Application runs without errors
- [ ] Can create account and login
- [ ] Can upload resume successfully
- [ ] Skills extracted correctly
- [ ] Recommendations generated
- [ ] Filters work properly
- [ ] UI looks correct
- [ ] No console errors
- [ ] Documentation reviewed

---

## 📝 Notes

**Date Tested:** _______________
**Tested By:** _______________
**Environment:** _______________
**Python Version:** _______________
**Browser:** _______________

**Additional Comments:**
_________________________________________________
_________________________________________________
_________________________________________________

---

## 🎉 Success Criteria

Installation is successful when:
✅ Application starts without errors
✅ Can upload and parse resume
✅ Skills extracted accurately (>80%)
✅ Recommendations generated (<5 seconds)
✅ All core features functional
✅ No critical bugs found

---

*Happy Testing! 🚀*
