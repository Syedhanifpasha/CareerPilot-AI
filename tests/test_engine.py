from app.engine import extract_skills, analyze_resume, recommend_jobs

def test_extract_skills_is_case_insensitive():
    assert extract_skills("Experienced in PYTHON, Java and MySQL") == ["java", "python", "sql"]

def test_extract_skills_avoids_partial_word_match():
    assert "java" not in extract_skills("javascript developer")

def test_analysis_returns_expected_contract():
    result = analyze_resume("Python developer with FastAPI, SQL, pandas and Git experience.")
    assert result["predicted_role"] in {
        "python developer", "java developer", "data analyst",
        "machine learning engineer", "frontend developer"
    }
    assert isinstance(result["skills"], list)
    assert isinstance(result["skill_gaps"], list)
    assert len(result["recommendations"]) > 0

def test_recommendations_have_bounded_scores():
    results = recommend_jobs("Python FastAPI SQL backend", ["python", "fastapi", "sql"])
    assert results
    assert all(0 <= item["match_score"] <= 100 for item in results)
