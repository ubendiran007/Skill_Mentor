# SkillMentor - Resume Upload Feature

## Overview
SkillMentor now includes intelligent resume parsing and analysis to provide personalized career recommendations automatically.

## Features

### 1. Resume Upload
- **Supported Formats**: PDF, DOCX, TXT
- **File Size Limit**: 5MB
- **Storage**: Resumes stored securely in `resumes/` directory

### 2. Automatic Parsing
The system automatically extracts:
- **Skills**: Technical and soft skills from resume content
- **Experience**: Years of professional experience
- **Contact Info**: Email and phone number
- **Education**: Degree and institution information

### 3. Smart Recommendations
- Generates job/internship recommendations based on parsed skills
- Applies location and stipend filters
- Shows match percentage for each opportunity
- No manual skill entry required

## Installation

1. Install required dependencies:
```bash
pip install -r requirements.txt
```

2. Ensure the `resumes/` directory exists:
```bash
mkdir resumes
```

3. Run the application:
```bash
python app.py
```

## Usage

### Upload Resume
1. Login to your SkillMentor account
2. Navigate to the dashboard
3. Click "Choose Resume" button
4. Select your resume file (PDF, DOCX, or TXT)
5. Click "Upload & Parse"
6. Review extracted skills and information

### Get Recommendations
1. After uploading resume, click "Get Resume-Based Recommendations"
2. Optionally apply location and stipend filters
3. View personalized job matches with similarity scores
4. Click "Apply Now" to visit job posting

### Update Resume
- Upload a new resume anytime to update your profile
- Previous resume will be replaced
- New recommendations generated automatically

## Technical Details

### Resume Parser (`resume_parser.py`)
- **PDF Parsing**: PyPDF2 library
- **DOCX Parsing**: python-docx library
- **Skill Extraction**: Pattern matching against 50+ common skills
- **Experience Detection**: Regex patterns for years of experience
- **Contact Extraction**: Email and phone number patterns

### API Endpoints

#### POST `/upload-resume`
Upload and parse resume file
- **Input**: Multipart form data with resume file
- **Output**: Parsed skills, experience, contact info
- **Authentication**: Required (session-based)

#### GET `/get-resume-data`
Retrieve user's stored resume data
- **Output**: Resume metadata and parsed information
- **Authentication**: Required

#### POST `/resume-recommendations`
Get job recommendations based on resume
- **Input**: Optional location and stipend filters
- **Output**: List of matching opportunities with scores
- **Authentication**: Required

### Data Storage
User resume data stored in `users.json`:
```json
{
  "id": 1,
  "name": "John Doe",
  "email": "john@example.com",
  "resume": {
    "filename": "user_1_resume.pdf",
    "upload_date": "2024-01-15T10:30:00",
    "parsed_skills": ["Python", "Machine Learning", "Data Science"],
    "experience_years": 3,
    "email": "john@example.com",
    "phone": "+1234567890"
  }
}
```

## Skill Detection
The parser recognizes 50+ skills including:
- **Programming**: Python, Java, JavaScript, C++, etc.
- **Web Development**: React, Angular, Node.js, Django, etc.
- **Data Science**: Machine Learning, TensorFlow, Pandas, etc.
- **Cloud**: AWS, Azure, GCP, Docker, Kubernetes
- **Design**: UI/UX, Figma, Photoshop, Adobe XD
- **Business**: Project Management, Agile, Business Analysis
- **Marketing**: SEO, Digital Marketing, Content Writing

## Security Features
- File type validation (only PDF, DOCX, TXT allowed)
- Secure filename handling with `secure_filename()`
- File size limit enforcement (5MB max)
- Session-based authentication required
- User-specific file naming to prevent conflicts

## Error Handling
- Invalid file type rejection
- File size limit enforcement
- Graceful parsing failure handling
- User-friendly error messages
- Fallback to manual search if parsing fails

## Future Enhancements
- Advanced NLP with spaCy for better skill extraction
- Education and certification parsing
- Work experience timeline extraction
- Resume quality scoring
- ATS (Applicant Tracking System) compatibility check
- Multi-language resume support

## Troubleshooting

### Resume not parsing correctly
- Ensure resume is in standard format
- Use clear section headings (Skills, Experience, Education)
- List skills explicitly rather than embedded in paragraphs
- Try converting to PDF if using DOCX

### No skills detected
- Add a dedicated "Skills" section to your resume
- List skills with common industry terms
- Use the manual search as fallback
- Update resume with more explicit skill mentions

### Upload fails
- Check file size (must be under 5MB)
- Verify file format (PDF, DOCX, or TXT only)
- Ensure stable internet connection
- Try logging out and back in

## Support
For issues or questions, please check the application logs or contact support.
