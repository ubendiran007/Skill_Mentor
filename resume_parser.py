import re
import PyPDF2
import docx
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}

COMMON_SKILLS = [
    'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node.js', 'express',
    'django', 'flask', 'spring', 'html', 'css', 'sql', 'mongodb', 'postgresql',
    'machine learning', 'deep learning', 'data science', 'artificial intelligence',
    'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy', 'matplotlib',
    'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'git', 'jenkins', 'ci/cd',
    'rest api', 'graphql', 'microservices', 'agile', 'scrum', 'jira',
    'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'swift', 'kotlin', 'typescript',
    'android', 'ios', 'flutter', 'react native', 'mobile development',
    'ui/ux', 'figma', 'adobe xd', 'photoshop', 'illustrator', 'sketch',
    'digital marketing', 'seo', 'sem', 'social media', 'content writing',
    'excel', 'powerpoint', 'tableau', 'power bi', 'data analysis', 'statistics',
    'project management', 'leadership', 'communication', 'problem solving',
    'business analysis', 'finance', 'accounting', 'hr', 'recruitment'
]

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(file_path):
    text = ""
    with open(file_path, 'rb') as file:
        pdf_reader = PyPDF2.PdfReader(file)
        for page in pdf_reader.pages:
            text += page.extract_text()
    return text

def extract_text_from_docx(file_path):
    doc = docx.Document(file_path)
    return '\n'.join([para.text for para in doc.paragraphs])

def extract_text_from_txt(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
        return file.read()

def extract_text(file_path):
    ext = file_path.rsplit('.', 1)[1].lower()
    if ext == 'pdf':
        return extract_text_from_pdf(file_path)
    elif ext == 'docx':
        return extract_text_from_docx(file_path)
    elif ext == 'txt':
        return extract_text_from_txt(file_path)
    return ""

def extract_skills(text):
    text_lower = text.lower()
    found_skills = []
    for skill in COMMON_SKILLS:
        if skill.lower() in text_lower:
            found_skills.append(skill.title())
    return list(set(found_skills))

def extract_email(text):
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    emails = re.findall(email_pattern, text)
    return emails[0] if emails else None

def extract_phone(text):
    phone_pattern = r'[\+\(]?[1-9][0-9 .\-\(\)]{8,}[0-9]'
    phones = re.findall(phone_pattern, text)
    return phones[0] if phones else None

def extract_experience_years(text):
    patterns = [
        r'(\d+)\+?\s*(?:years?|yrs?)\s*(?:of)?\s*(?:experience|exp)',
        r'experience[:\s]+(\d+)\+?\s*(?:years?|yrs?)',
    ]
    for pattern in patterns:
        match = re.search(pattern, text.lower())
        if match:
            return int(match.group(1))
    return 0

def parse_resume(file_path):
    text = extract_text(file_path)
    
    return {
        'skills': extract_skills(text),
        'email': extract_email(text),
        'phone': extract_phone(text),
        'experience_years': extract_experience_years(text),
        'raw_text': text[:500]
    }
