"""Explainable resume parsing, role prediction and job matching."""
from pathlib import Path
import re
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "jobs.csv"
SKILLS = {
    "python": ["python"], "java": ["java"], "sql": ["sql", "mysql", "postgresql", "sqlite"],
    "machine learning": ["machine learning", "scikit-learn", "sklearn"],
    "data analysis": ["data analysis", "pandas", "numpy", "excel"],
    "html": ["html"], "css": ["css"], "javascript": ["javascript"],
    "fastapi": ["fastapi"], "django": ["django"], "flask": ["flask"],
    "react": ["react"], "git": ["git", "github"], "docker": ["docker"],
    "communication": ["communication", "presentation"], "power bi": ["power bi"],
    "tensorflow": ["tensorflow"], "nlp": ["nlp", "natural language processing"],
}

TRAINING = [
    ("python developer", "python django flask fastapi api pytest backend programming"),
    ("python developer", "python pandas automation scripting flask rest api"),
    ("java developer", "java spring boot maven jdbc hibernate backend"),
    ("java developer", "java object oriented programming collections spring api"),
    ("data analyst", "sql excel python pandas power bi tableau dashboards"),
    ("data analyst", "statistics sql data visualization numpy reporting"),
    ("machine learning engineer", "python machine learning scikit-learn tensorflow nlp model"),
    ("machine learning engineer", "python deep learning neural networks pandas model deployment"),
    ("frontend developer", "html css javascript react responsive ui web"),
    ("frontend developer", "javascript html css react frontend accessibility"),
]

def extract_skills(text):
    normalized = re.sub(r"\s+", " ", (text or "").lower())
    found = []
    for skill, aliases in SKILLS.items():
        if any(re.search(r"(?<![a-z0-9+#])" + re.escape(alias) + r"(?![a-z0-9+#])", normalized) for alias in aliases):
            found.append(skill)
    return sorted(found)

def _model():
    x, y = zip(*TRAINING)
    model = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), stop_words="english")),
        ("classifier", LogisticRegression(max_iter=1000, random_state=42)),
    ])
    model.fit(y, x)
    return model

ROLE_MODEL = _model()

def load_jobs():
    return pd.read_csv(DATA_PATH).fillna("")

def recommend_jobs(resume_text, skills, top_n=5):
    jobs = load_jobs()
    if jobs.empty:
        return []
    corpus = [resume_text or " ".join(skills)] + (
        jobs["title"] + " " + jobs["role"] + " " + jobs["description"] + " " + jobs["skills"]
    ).tolist()
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(corpus)
    scores = cosine_similarity(matrix[0:1], matrix[1:]).ravel()
    jobs = jobs.copy()
    jobs["match_score"] = scores
    jobs = jobs.sort_values(["match_score", "title"], ascending=[False, True]).head(top_n)
    return [
        {"id": str(r.id), "title": r.title, "company": r.company, "role": r.role,
         "match_score": round(float(r.match_score) * 100, 1),
         "skills": [s.strip() for s in str(r.skills).split("|") if s.strip()],
         "description": r.description}
        for r in jobs.itertuples()
    ]

def analyze_resume(text, top_n=5):
    if not text or not text.strip():
        raise ValueError("Resume text is empty.")
    skills = extract_skills(text)
    predicted = str(ROLE_MODEL.predict([text])[0])
    recommendations = recommend_jobs(text, skills, top_n=top_n)
    target_skills = set()
    for job in recommendations[:3]:
        target_skills.update(job["skills"])
    gaps = sorted(target_skills - set(skills))
    return {
        "predicted_role": predicted,
        "skills": skills,
        "skill_gaps": gaps,
        "recommendations": recommendations,
        "disclaimer": "Role prediction and match scores are experimental decision-support signals, not hiring guarantees.",
    }

def extract_pdf_text(file_bytes):
    """Extract text from a PDF byte string using pypdf."""
    from io import BytesIO
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("Install pypdf to parse PDF files.") from exc
    reader = PdfReader(BytesIO(file_bytes))
    return "\n".join(page.extract_text() or "" for page in reader.pages)
