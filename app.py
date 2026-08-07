import streamlit as st
from database import init_db, save_history, retreive_history, delete_history_entry
from authentication import init_session_setup, login_page, logout
import pandas as pd
import json

from utils import (
    preprocess_text,
    extract_skills,
    extract_text_from_file,
    rank_resumes
)

# PAGE CONFIG
st.set_page_config(
    page_title="AI Resume Screening System",
    page_icon="📄",
    layout="wide"
)

# INITIALIZE DATABASE + SESSION STATE
init_db()
init_session_setup()

# LOGIN GATE
if not st.session_state.logged_in:
    login_page()
    st.stop()

current_user = st.session_state.user

# HEADER
st.title("📄 AI-Based Resume Screening and Candidate Ranking System")
st.markdown("""
This application helps recruiters automatically **screen resumes** and **rank candidates**
based on a given **Job Description** using **AI/NLP techniques**.
""")

# SIDEBAR
st.sidebar.success(f"Logged in as **{current_user['USERNAME']}**")
if st.sidebar.button("Log Out"):
    logout()

page = st.sidebar.radio("Navigate", ["Screen Resumes", "My History"])
st.sidebar.header("⚙️ Settings")
similarity_weight = st.sidebar.slider("Similarity Weight", 0.0, 1.0, 0.7, 0.05)
skill_weight = 1.0 - similarity_weight
st.sidebar.write(f"Skill Weight: **{skill_weight:.2f}**")

st.sidebar.markdown("---")
st.sidebar.info("""
**Technologies Used**
- Python
- Streamlit
- Pandas
- Scikit-learn
- PyPDF2
""")

# =====================================================
# PAGE 1: SCREEN RESUMES
# =====================================================
if page == "Screen Resumes":

    st.subheader("1️⃣ Enter Job Description")
    job_description = st.text_area(
        "Paste the job description here",
        height=220,
        placeholder="Example: We are looking for a Python Developer with AI, ML, Pandas, NumPy, NLP skills..."
    )

    st.subheader("2️⃣ Upload Resumes")
    uploaded_files = st.file_uploader(
        "Upload multiple resume files (.txt or .pdf)",
        type=["txt", "pdf"],
        accept_multiple_files=True
    )

    if st.button("🚀 Analyze and Rank Candidates"):
        if not job_description.strip():
            st.warning("Please enter a Job Description.")
        elif not uploaded_files:
            st.warning("Please upload at least one resume.")
        else:
            with st.spinner("Analyzing resumes... Please wait..."):
                # Clean job description
                cleaned_jd = preprocess_text(job_description)

                # Extract job description skills
                jd_skills = extract_skills(cleaned_jd)

                # Read resumes
                resume_names = []
                resume_texts = []

                for file in uploaded_files:
                    text = extract_text_from_file(file)
                    if text.strip():
                        resume_names.append(file.name)
                        resume_texts.append(text)

                if len(resume_texts) == 0:
                    st.error("No valid text could be extracted from uploaded files.")
                else:
                    # Rank resumes
                    ranked_df = rank_resumes(
                        cleaned_jd,
                        resume_names,
                        resume_texts,
                        similarity_weight=similarity_weight,
                        skill_weight=skill_weight
                    )

                    # SAVE EACH RESULT TO HISTORY
                    for _, row in ranked_df.iterrows():
                        save_history(
                            user_id=current_user["id"],
                            job_description=job_description,
                            resume_name=row["Resume Name"],
                            similarity_score=row["Similarity Score (%)"],
                            skill_score=row["Skill Match Score (%)"],
                            final_score=row["Final Score (%)"],
                            matched_skills=row["Matched Skills"]
                        )

                    # RESULTS
                    st.success("Analysis completed successfully! Results have been saved to your history.")

                    st.subheader("📌 Skills Identified in Job Description")
                    if jd_skills:
                        st.write(", ".join(jd_skills))
                    else:
                        st.write("No major skills identified.")

                    st.subheader("🏆 Candidate Ranking Results")
                    st.dataframe(ranked_df, use_container_width=True)

                    # Best candidate highlight
                    top_candidate = ranked_df.iloc[0]
                    st.subheader("🥇 Best Matching Candidate")
                    st.info(
                        f"**{top_candidate['Resume Name']}** with Final Score: **{top_candidate['Final Score (%)']}%**"
                    )

                    # Download button
                    csv = ranked_df.to_csv(index=False).encode("utf-8")
                    st.download_button(
                        label="📥 Download Ranking Report (CSV)",
                        data=csv,
                        file_name="ranked_candidates.csv",
                        mime="text/csv"
                    )

                    # Charts section
                    st.subheader("📊 Score Visualization")
                    chart_df = ranked_df[["Resume Name", "Final Score (%)"]].set_index("Resume Name")
                    st.bar_chart(chart_df)

                    # Expandable details
                    st.subheader("🔍 Detailed Candidate Insights")
                    for _, row in ranked_df.iterrows():
                        with st.expander(f"View details for {row['Resume Name']}"):
                            st.write(f"**Similarity Score:** {row['Similarity Score (%)']}%")
                            st.write(f"**Skill Match Score:** {row['Skill Match Score (%)']}%")
                            st.write(f"**Final Score:** {row['Final Score (%)']}%")
                            st.write(f"**Matched Skills:** {row['Matched Skills']}")

# =====================================================
# PAGE 2: MY HISTORY
# =====================================================
elif page == "My History":

    st.subheader("🕘 Your Past Screening Results")

    history = retreive_history(current_user["id"])

    if not history:
        st.info("You haven't screened any resumes yet. Go to 'Screen Resumes' to get started.")
    else:
        history_df = pd.DataFrame(history)
        history_df = history_df.rename(columns={
            "RESUME_NAME": "Resume Name",
            "FINAL_SCORE": "Final Score (%)",
            "SIMILARITY_SCORE": "Similarity Score (%)",
            "SKILL_SCORE": "Skill Match Score (%)",
            "MATCHED_SKILLS": "Matched Skills",
            "CREATED_AT": "Date"
        })

        display_cols = ["Date", "Resume Name", "Similarity Score (%)",
                         "Skill Match Score (%)", "Final Score (%)", "Matched Skills"]
        st.dataframe(history_df[display_cols], use_container_width=True)

        st.markdown("---")
        st.subheader("🗑️ Delete an Entry")
        entry_options = {
            f"#{row['id']} — {row['RESUME_NAME']} ({row['CREATED_AT']})": row["id"]
            for row in history
        }
        selected_label = st.selectbox("Select an entry to delete", list(entry_options.keys()))
        if st.button("Delete Selected Entry"):
            delete_history_entry(entry_options[selected_label], current_user["id"])
            st.success("Entry deleted.")
            st.rerun()
