# CareerPilot AI 🎯

**An explainable AI career-intelligence demo** that extracts skills from PDF resumes, predicts a likely job-role category, identifies skill gaps against matching sample roles, and stores analysis history in SQL.

## Features
- PDF resume text extraction with PyPDF
- Skill detection using a transparent, editable keyword/alias dictionary
- Role classification with a scikit-learn TF-IDF + Logistic Regression pipeline
- Job matching using TF-IDF cosine similarity against a local sample job catalogue
- Skill-gap suggestions derived from the closest sample roles
- Streamlit dashboard and FastAPI REST API
- SQLite persistence, automated tests and GitHub Actions CI

## Architecture
```text
PDF Resume
   |
PyPDF text extraction
   |
Skill extraction ----> TF-IDF + Logistic Regression role classifier
   |                                  |
   +----------> TF-IDF job matching <-+
                         |
               Skill-gap comparison
                         |
             Streamlit UI / FastAPI
                         |
                   SQLite DB
```

## Quick start (Windows PowerShell)
1. Install Python 3.10 or newer.
2. Clone the repository and enter its folder:
   ```powershell
   git clone https://github.com/Syedhanifpasha/CareerPilot-AI.git
   cd CareerPilot-AI
   ```
3. Create and activate a virtual environment:
   ```powershell
   py -3 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
4. Install dependencies:
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
5. Start the dashboard:
   ```powershell
   streamlit run dashboard.py
   ```
   Or start the API in another terminal:
   ```powershell
   uvicorn app.main:app --reload
   ```
   API docs: http://127.0.0.1:8000/docs

## Run tests
```powershell
python -m pytest -q
```

## API
- `GET /health` — service health
- `POST /analyze` — multipart PDF upload; optional `name` and `email` fields
- `GET /analyses` — saved analysis history

## Database
SQLite is created automatically at `data/careerpilot.db` on first use. Set `CAREERPILOT_DB` to change the database file path. The schema is in `app/database.py`.

## Project structure
```text
app/
  database.py       # SQLite schema and persistence
  engine.py         # skill extraction, ML classifier, job matching
  main.py           # FastAPI endpoints
data/jobs.csv       # Clearly labelled sample job catalogue
tests/              # Engine, database and API tests
dashboard.py        # Streamlit UI
.github/workflows/  # GitHub Actions test workflow
```

## Important limitations and responsible use
- The included job listings are **synthetic sample data**, not live vacancies or real employers.
- The classifier is trained on a small, hand-authored demonstration dataset. Its predictions are educational and require a larger, representative, bias-reviewed dataset before real-world use.
- Match scores are relative text-similarity scores, not probabilities of selection or employment.
- Resume files are processed in memory and are not retained; only the candidate details entered and analysis outputs are stored locally in SQLite.
- Do not upload sensitive personal information when demonstrating the public repository.
- This project is not an automated hiring or rejection system.

## Future improvements
- Add opt-in live job-source integrations and data freshness checks.
- Add multilingual resume parsing and user-controlled data deletion.
- Evaluate the classifier with stratified cross-validation and publish measured metrics.
- Add PostgreSQL deployment configuration, authentication and role-based access.
