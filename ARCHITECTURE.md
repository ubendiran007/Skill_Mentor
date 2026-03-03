# SkillMentor Resume Feature - System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│                     (Browser - HTML/CSS/JS)                     │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTP Requests
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                      FLASK APPLICATION                          │
│                         (app.py)                                │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              AUTHENTICATION LAYER                        │  │
│  │  - Session Management                                    │  │
│  │  - User Login/Signup                                     │  │
│  │  - Access Control                                        │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              RESUME PROCESSING ROUTES                    │  │
│  │  - POST /upload-resume                                   │  │
│  │  - GET /get-resume-data                                  │  │
│  │  - POST /resume-recommendations                          │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              MANUAL SEARCH ROUTES                        │  │
│  │  - POST /recommend                                       │  │
│  │  - GET /dashboard                                        │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                ┌────────────┴────────────┐
                │                         │
                ▼                         ▼
┌───────────────────────────┐  ┌──────────────────────────┐
│   RESUME PARSER MODULE    │  │   ML RECOMMENDATION      │
│   (resume_parser.py)      │  │   ENGINE                 │
│                           │  │                          │
│  ┌─────────────────────┐  │  │  ┌────────────────────┐ │
│  │ File Type Handler   │  │  │  │ TF-IDF Vectorizer  │ │
│  │ - PDF (PyPDF2)      │  │  │  │ (tfidf_vectorizer  │ │
│  │ - DOCX (python-docx)│  │  │  │  .pkl)             │ │
│  │ - TXT (native)      │  │  │  └────────────────────┘ │
│  └─────────────────────┘  │  │                          │
│                           │  │  ┌────────────────────┐ │
│  ┌─────────────────────┐  │  │  │ KNN Model          │ │
│  │ Text Extraction     │  │  │  │ (skillmentor_knn   │ │
│  │ - Extract raw text  │  │  │  │  _model.pkl)       │ │
│  │ - Clean formatting  │  │  │  └────────────────────┘ │
│  └─────────────────────┘  │  │                          │
│                           │  │  ┌────────────────────┐ │
│  ┌─────────────────────┐  │  │  │ Similarity Search  │ │
│  │ Information Parser  │  │  │  │ - Cosine distance  │ │
│  │ - Skills (50+)      │  │  │  │ - Top-N matches    │ │
│  │ - Experience years  │  │  │  │ - Score ranking    │ │
│  │ - Email/Phone       │  │  │  └────────────────────┘ │
│  └─────────────────────┘  │  └──────────────────────────┘
└───────────────────────────┘
                │
                ▼
┌───────────────────────────────────────────────────────────────┐
│                      DATA STORAGE LAYER                       │
│                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │ users.json   │  │ resumes/     │  │ preprocessed_    │   │
│  │              │  │              │  │ internshala.csv  │   │
│  │ - User data  │  │ - PDF files  │  │                  │   │
│  │ - Credentials│  │ - DOCX files │  │ - Job listings   │   │
│  │ - Resume     │  │ - TXT files  │  │ - Internships    │   │
│  │   metadata   │  │              │  │ - Opportunities  │   │
│  └──────────────┘  └──────────────┘  └──────────────────┘   │
└───────────────────────────────────────────────────────────────┘
```

## Data Flow Diagram

### Resume Upload Flow

```
┌──────────┐
│  User    │
│ Selects  │
│  Resume  │
└────┬─────┘
     │
     │ 1. File Selection
     ▼
┌──────────────────┐
│  JavaScript      │
│  handleResume    │
│  Select()        │
└────┬─────────────┘
     │
     │ 2. FormData Creation
     ▼
┌──────────────────┐
│  POST Request    │
│  /upload-resume  │
└────┬─────────────┘
     │
     │ 3. File Upload
     ▼
┌──────────────────┐
│  Flask Route     │
│  - Validate file │
│  - Save to disk  │
└────┬─────────────┘
     │
     │ 4. File Path
     ▼
┌──────────────────┐
│  Resume Parser   │
│  - Extract text  │
│  - Parse skills  │
│  - Find contact  │
└────┬─────────────┘
     │
     │ 5. Parsed Data
     ▼
┌──────────────────┐
│  Update User     │
│  Profile in      │
│  users.json      │
└────┬─────────────┘
     │
     │ 6. Success Response
     ▼
┌──────────────────┐
│  Display Skills  │
│  on Dashboard    │
└──────────────────┘
```

### Recommendation Generation Flow

```
┌──────────┐
│  User    │
│  Clicks  │
│ "Get Rec"│
└────┬─────┘
     │
     │ 1. Button Click
     ▼
┌──────────────────┐
│  JavaScript      │
│  getResume       │
│  Recommendations │
└────┬─────────────┘
     │
     │ 2. POST Request
     ▼
┌──────────────────┐
│  Flask Route     │
│  /resume-        │
│  recommendations │
└────┬─────────────┘
     │
     │ 3. Get User Resume
     ▼
┌──────────────────┐
│  Load Resume     │
│  Data from       │
│  users.json      │
└────┬─────────────┘
     │
     │ 4. Skills Text
     ▼
┌──────────────────┐
│  TF-IDF          │
│  Vectorization   │
│  (Transform)     │
└────┬─────────────┘
     │
     │ 5. Feature Vector
     ▼
┌──────────────────┐
│  KNN Model       │
│  - Find nearest  │
│  - Calculate     │
│    similarity    │
└────┬─────────────┘
     │
     │ 6. Job Indices
     ▼
┌──────────────────┐
│  Apply Filters   │
│  - Location      │
│  - Stipend       │
└────┬─────────────┘
     │
     │ 7. Filtered Results
     ▼
┌──────────────────┐
│  Format Response │
│  - Add scores    │
│  - Sort by match │
└────┬─────────────┘
     │
     │ 8. JSON Response
     ▼
┌──────────────────┐
│  Display Cards   │
│  on Dashboard    │
└──────────────────┘
```

## Component Interaction Matrix

```
┌─────────────────┬──────────┬──────────┬──────────┬──────────┐
│                 │   User   │  Flask   │  Parser  │    ML    │
│                 │    UI    │   App    │  Module  │  Engine  │
├─────────────────┼──────────┼──────────┼──────────┼──────────┤
│ Upload Resume   │    ✓     │    ✓     │    ✓     │    ✗     │
├─────────────────┼──────────┼──────────┼──────────┼──────────┤
│ Parse Skills    │    ✗     │    ✓     │    ✓     │    ✗     │
├─────────────────┼──────────┼──────────┼──────────┼──────────┤
│ Get Recommend   │    ✓     │    ✓     │    ✗     │    ✓     │
├─────────────────┼──────────┼──────────┼──────────┼──────────┤
│ Display Results │    ✓     │    ✓     │    ✗     │    ✗     │
├─────────────────┼──────────┼──────────┼──────────┼──────────┤
│ Apply Filters   │    ✓     │    ✓     │    ✗     │    ✓     │
└─────────────────┴──────────┴──────────┴──────────┴──────────┘

Legend: ✓ = Involved, ✗ = Not Involved
```

## Security Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    SECURITY LAYERS                          │
│                                                             │
│  Layer 1: Input Validation                                 │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ - File type checking (PDF, DOCX, TXT only)           │ │
│  │ - File size limit (5MB max)                          │ │
│  │ - Filename sanitization (secure_filename)            │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
│  Layer 2: Authentication                                   │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ - Session-based authentication                        │ │
│  │ - Login required for all resume operations           │ │
│  │ - User-specific data access                          │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
│  Layer 3: File Storage                                     │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ - User-specific naming (user_ID_filename)            │ │
│  │ - Local storage (no cloud exposure)                  │ │
│  │ - Isolated resume directory                          │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
│  Layer 4: Data Privacy                                     │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ - No third-party API calls                           │ │
│  │ - Local processing only                              │ │
│  │ - User data not shared                               │ │
│  └───────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## Technology Stack

```
┌─────────────────────────────────────────────────────────────┐
│                    TECHNOLOGY STACK                         │
│                                                             │
│  Frontend                                                   │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ HTML5 │ CSS3 │ JavaScript (Vanilla) │ Fetch API       │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
│  Backend                                                    │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ Python 3.x │ Flask 2.3.3 │ Flask-CORS                 │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
│  Machine Learning                                           │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ scikit-learn │ TF-IDF │ KNN │ NumPy │ Pandas          │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
│  Resume Parsing                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ PyPDF2 │ python-docx │ Regex │ Werkzeug              │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
│  Data Storage                                               │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ JSON (users.json) │ CSV (dataset) │ Pickle (models)  │ │
│  └───────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    LOCAL DEPLOYMENT                         │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              Development Server                     │   │
│  │         Flask Built-in Server (127.0.0.1:5000)     │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  For Production (Recommended):                              │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Nginx/Apache → Gunicorn/uWSGI → Flask App         │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  File Structure:                                            │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  /SkillMentor/                                      │   │
│  │    ├── app.py                                       │   │
│  │    ├── resume_parser.py                            │   │
│  │    ├── requirements.txt                            │   │
│  │    ├── users.json                                  │   │
│  │    ├── resumes/                                    │   │
│  │    ├── *.pkl (models)                              │   │
│  │    └── *.csv (dataset)                             │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

*This architecture supports scalability, security, and maintainability*
