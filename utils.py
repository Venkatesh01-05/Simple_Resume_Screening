import re
import pandas as pd
from io import StringIO
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from PyPDF2 import PdfReader

# -----------------------------------
# PREDEFINED SKILLS DATABASE
# -----------------------------------
SKILLS_DB = [
    "python", "java", "c++", "machine learning", "artificial intelligence",
    "deep learning", "data analysis", "pandas", "numpy", "scikit-learn",
    "tensorflow", "keras", "sql", "nlp", "data preprocessing",
    "model building", "data visualization", "matplotlib", "power bi",
    "excel", "flask", "streamlit", "statistics", "data mining"
]

# -----------------------------------
# TEXT PREPROCESSING
# -----------------------------------
def preprocess_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

# -----------------------------------
# EXTRACT TEXT FROM TXT OR PDF
# -----------------------------------
def extract_text_from_file(uploaded_file):
    try:
        file_name = uploaded_file.name.lower()

        if file_name.endswith(".txt"):
            return StringIO(uploaded_file.getvalue().decode("utf-8")).read()

        elif file_name.endswith(".pdf"):
            pdf_reader = PdfReader(uploaded_file)
            text = ""
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + " "
            return text

        return ""
    except Exception:
        return ""

# -----------------------------------
# EXTRACT SKILLS
# -----------------------------------
def extract_skills(text):
    found_skills = []
    text = preprocess_text(text)

    for skill in SKILLS_DB:
        if skill in text:
            found_skills.append(skill)

    return sorted(list(set(found_skills)))

# -----------------------------------
# COMPUTE SIMILARITY
# -----------------------------------
def compute_similarity(job_description, resume_text):
    documents = [job_description, resume_text]
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(documents)
    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2]).flatten()[0]
    return similarity * 100

# -----------------------------------
# COMPUTE SKILL MATCH
# -----------------------------------
def compute_skill_match(job_skills, resume_skills):
    if len(job_skills) == 0:
        return 0.0, []

    matched = set(job_skills).intersection(set(resume_skills))
    score = (len(matched) / len(job_skills)) * 100
    return round(score, 2), sorted(list(matched))

# -----------------------------------
# RANK RESUMES
# -----------------------------------
def rank_resumes(job_description, resume_names, resume_texts, similarity_weight=0.7, skill_weight=0.3):
    job_skills = extract_skills(job_description)
    results = []

    for name, resume in zip(resume_names, resume_texts):
        cleaned_resume = preprocess_text(resume)

        # Similarity score
        similarity_score = compute_similarity(job_description, cleaned_resume)

        # Extract resume skills
        resume_skills = extract_skills(cleaned_resume)

        # Skill match score
        skill_score, matched_skills = compute_skill_match(job_skills, resume_skills)

        # Final weighted score
        final_score = round((similarity_weight * similarity_score) + (skill_weight * skill_score), 2)

        results.append({
            "Resume Name": name,
            "Similarity Score (%)": round(similarity_score, 2),
            "Skill Match Score (%)": round(skill_score, 2),
            "Final Score (%)": final_score,
            "Matched Skills": ", ".join(matched_skills) if matched_skills else "None"
        })

    df = pd.DataFrame(results)
    df = df.sort_values(by="Final Score (%)", ascending=False).reset_index(drop=True)
    return df