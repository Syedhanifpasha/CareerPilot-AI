import json
from app import database

def test_save_and_list_analysis(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    result = {"predicted_role": "python developer", "skills": ["python"],
              "recommendations": [{"title": "Junior Python Developer"}]}
    candidate_id = database.save_analysis("Test Candidate", "test@example.com", "resume.pdf", result)
    rows = database.list_analyses()
    assert candidate_id == 1
    assert len(rows) == 1
    assert rows[0]["predicted_role"] == "python developer"
    assert json.loads(rows[0]["skills_json"]) == ["python"]
