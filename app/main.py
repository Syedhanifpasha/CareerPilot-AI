"""FastAPI service for resume analysis."""
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from app.engine import analyze_resume, extract_pdf_text
from app.database import init_db, save_analysis, list_analyses

app = FastAPI(title="CareerPilot AI API", version="1.0.0",
              description="Explainable resume analysis and job matching demo.")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"status": "ok", "service": "CareerPilot AI"}

@app.post("/analyze")
async def analyze(file: UploadFile = File(...), name: str = Form(""),
                  email: str = Form("")):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF resume.")
    data = await file.read()
    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File exceeds the 5 MB limit.")
    try:
        text = extract_pdf_text(data)
        result = analyze_resume(text)
        candidate_id = save_analysis(name, email, file.filename, result)
        result["candidate_id"] = candidate_id
        return result
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@app.get("/analyses")
def analyses():
    return {"items": list_analyses()}
