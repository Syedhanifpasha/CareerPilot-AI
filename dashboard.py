"""Streamlit dashboard for CareerPilot AI."""
import streamlit as st
from app.engine import analyze_resume, extract_pdf_text
from app.database import init_db, save_analysis, list_analyses

st.set_page_config(page_title="CareerPilot AI", page_icon="🎯", layout="wide")
init_db()
st.title("🎯 CareerPilot AI")
st.caption("Resume intelligence • Role prediction • Skill-gap analysis • Job matching")
st.info("Demo decision-support tool. It does not guarantee interviews, offers, or hiring outcomes.")

tab1, tab2 = st.tabs(["Analyze resume", "Analysis history"])
with tab1:
    name = st.text_input("Candidate name")
    email = st.text_input("Email (optional)")
    upload = st.file_uploader("Upload your resume (PDF, max 5 MB)", type=["pdf"])
    if st.button("Analyze resume", type="primary", disabled=upload is None):
        if upload.size > 5 * 1024 * 1024:
            st.error("Please upload a PDF smaller than 5 MB.")
        else:
            try:
                resume_text = extract_pdf_text(upload.getvalue())
                result = analyze_resume(resume_text)
                candidate_id = save_analysis(name, email, upload.name, result)
                st.session_state["latest_result"] = result
                st.session_state["latest_id"] = candidate_id
            except Exception as exc:
                st.error(str(exc))
    result = st.session_state.get("latest_result")
    if result:
        st.subheader("Analysis results")
        st.metric("Suggested role", result["predicted_role"])
        st.write("**Skills detected:**", ", ".join(result["skills"]) or "No supported skills detected")
        st.write("**Potential skills to build:**", ", ".join(result["skill_gaps"]) or "No gaps identified from these matches")
        st.subheader("Recommended sample roles")
        st.dataframe(result["recommendations"], use_container_width=True)
        st.caption(result["disclaimer"])
with tab2:
    history = list_analyses()
    if history:
        st.dataframe(history, use_container_width=True)
    else:
        st.write("No resume analyses saved yet.")
