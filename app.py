from flask import Flask, request, render_template
import pickle
import docx
from PyPDF2 import PdfReader
import spacy
import re
import os

app = Flask(__name__)

# Load models
rf_classifier = pickle.load(open('models/rf_classifier_categorization.pkl', 'rb'))
tfidf_vectorizer = pickle.load(open('models/tfidf_vectorizer_categorization.pkl', 'rb'))
rf_classifier_job_recommendation = pickle.load(open(r'C:\Users\dell\rf_classifier_job_recommendation.pkl', 'rb'))
tfidf_vectorizer_job_recommendation = pickle.load(open(r'C:\Users\dell\tfidf_vectorizer_job_recommendation.pkl', 'rb'))

# Helper: Convert PDF to text
def pdf_to_text(file):
    reader = PdfReader(file)
    text = ''
    for page in range(len(reader.pages)):
        text += reader.pages[page].extract_text()
    return text

# Helper: Clean resume
def cleanResume(txt):
    special_chars = """!"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"""
    escaped_chars = re.escape(special_chars)

    cleanText = re.sub(r'http\S+\s*', ' ', txt)
    cleanText = re.sub(r'RT|cc', ' ', cleanText)
    cleanText = re.sub(r'#\S+', ' ', cleanText)
    cleanText = re.sub(r'@\S+', ' ', cleanText)
    cleanText = re.sub(rf'[{escaped_chars}]', ' ', cleanText)
    cleanText = re.sub(r'[^\x00-\x7f]', ' ', cleanText)
    cleanText = re.sub(r'\s+', ' ', cleanText)
    return cleanText.strip()

# Predict category
def predict_category(resume_text):
    cleaned_text = cleanResume(resume_text)
    resume_tfidf = tfidf_vectorizer.transform([cleaned_text])
    predicted_category = rf_classifier.predict(resume_tfidf)[0]
    return predicted_category

# Prediction and Category Name
def job_recommendation(resume_text):
    resume_text = cleanResume(resume_text)
    resume_tfidf = tfidf_vectorizer_job_recommendation.transform([resume_text])
    recommended_job = rf_classifier_job_recommendation.predict(resume_tfidf)[0]
    return recommended_job

# resume parsing
import re

def extract_contact_number_from_resume(text):
    contact_number = None

    # Use regex pattern to find a potential contact number
    pattern = r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b"
    match = re.search(pattern, text)
    if match:
        contact_number = match.group()
    return contact_number

import re

def extract_email_from_resume(text):
    email = None

    # Use regex pattern to find a potential email address
    pattern = r"\b[A-Za-z0-9.%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    match = re.search(pattern, text)
    if match:
        email = match.group()
    return email

import re

def extract_skills_from_resume(text):
    # list of predefined skills
    skills_list = ["Python", "Java", "C++", "C#", "JavaScript", "Go", "PHP", "Ruby",
                   "React", "Angular", "Node.js", "Django", "Flask", "Spring Boot",
                   "Git", "Docker", "Kubernetes", "Jenkins", "VS Code", "GitHub", "Python", "R", "SQL", "Excel",
                   "Jupyter", "NumPy", "Pandas",
                   "Scikit-learn", "Matplotlib", "Seaborn", "EDA", "Data Visualization",
                   "Hypothesis Testing", "Supervised Learning", "Unsupervised Learning", "Neural Networks",
                   "NLP", "TensorFlow", "Keras", "PyTorch", "OpenCV", "NLTK",
                   "Transformers", "Chatbots", "Classification", "Clustering", "HTML", "CSS", "JavaScript", "React",
                   "Bootstrap", "Tailwind",
                   "Node.js", "Express.js", "Django", "Flask", "REST API", "JWT",
                   "MongoDB", "MySQL", "AWS", "Azure", "Google Cloud", "Docker", "Kubernetes", "Jenkins",
                   "Ansible", "Terraform", "CI/CD", "Prometheus", "Grafana", "GitHub Actions", "Ethical Hacking",
                   "Penetration Testing", "Threat Analysis",
                   "Wireshark", "Burp Suite", "Metasploit", "Nmap",
                   "CEH", "CompTIA Security+", "CISSP", "Kotlin", "Java", "Swift", "Flutter", "React Native",
                   "Firebase",
                   "SQLite", "UI/UX", "Push Notifications", "Mobile APIs", "Figma", "Adobe XD", "Sketch", "Canva",
                   "Photoshop",
                   "Wireframing", "Prototyping", "User Research", "Interaction Design", "Project Management",
                   "Strategic Planning", "Agile", "Scrum",
                   "Business Analysis", "Stakeholder Management", "Market Research",
                   "Budgeting"]
    skills = []
    for skill in skills_list:
          pattern = r"\b{}\b".format(re.escape(skill))
          match = re.search(pattern, text, re.IGNORECASE)
          if match:
              skills.append(skill)
    return skills

import re


def extract_education_from_resume(text):
    education = []

    # list of education keywords to match against
    education_keywords = [
        # Degrees
        "B.Tech", "B.E", "BSc", "B.Sc", "BA", "B.A", "BCA", "BBA",
        "M.Tech", "M.E", "MSc", "M.Sc", "MA", "M.A", "MBA", "MCA",
        "PhD", "Doctorate", "Diploma", "Certificate", "Postgraduate", "Undergraduate",

        # Expanded forms
        "Bachelor of Technology", "Bachelor of Engineering", "Bachelor of Science",
        "Bachelor of Arts", "Bachelor of Computer Applications", "Bachelor of Business Administration",
        "Master of Technology", "Master of Engineering", "Master of Science",
        "Master of Arts", "Master of Business Administration", "Master of Computer Applications",
        "Doctor of Philosophy",

        # Education-related terms
        "Graduation", "Post Graduation", "PG", "UG", "Intermediate", "Higher Secondary",
        "Senior Secondary", "High School", "Secondary School",

        # Boards/Universities
        "CBSE", "ICSE", "State Board", "University", "College", "Institute", "School",

        # Common streams/majors
        "Computer Science", "Information Technology", "Electronics", "Electrical", "Mechanical",
        "Civil", "Mathematics", "Physics", "Chemistry", "Biology", "Commerce", "Business", "Management"]

    for keyword in education_keywords:
        pattern = r"(?i)\b{}\b".format(re.escape(keyword))
        match = re.search(pattern, text)
        if match:
            education.append(match.group())

    return education

nlp = spacy.load("en_core_web_sm")

def extract_name_from_resume(text):
    name = None
    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            name = ent.text
            break
    return name




# Routes
@app.route("/")
def resume():
    return render_template('resume.html')

@app.route("/upload", methods=["POST"])
def upload():
    if 'resume' in request.files:
        file = request.files['resume']
        filename = file.filename

        if filename.endswith('.pdf'):
            text = pdf_to_text(file)
        elif filename.endswith('.txt'):
            text = file.read().decode('utf-8')
        elif filename.endswith('.docx'):
            doc = docx.Document(file)
            text = "\n".join([para.text for para in doc.paragraphs])
        else:
            return render_template('resume.html', message="Invalid file format. Please upload a PDF, DOCX, or TXT file.")

        predicted_category = predict_category(text)
        recommended_job = job_recommendation(text)
        phone = extract_contact_number_from_resume(text)
        email = extract_email_from_resume(text)
        extracted_skills = extract_skills_from_resume(text)
        extracted_education = extract_education_from_resume(text)
        name = extract_name_from_resume(text)

        return render_template('resume.html', predicted_category=predicted_category, recommended_job= recommended_job,phone= phone, email= email, extracted_skills= extracted_skills, extracted_education= extracted_education, name= name)
    return render_template('resume.html', message="No file uploaded.")

# Main
if __name__ == "__main__":
    app.run(debug=True)

