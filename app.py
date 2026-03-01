import streamlit as st
import pandas as pd
import os
import re
import plotly.express as px

from utils.text_extraction import extract_pdf, extract_docx
from utils.text_cleaning import clean_text
from utils.similarity import UniversalMatcher
from utils.skill_extraction import extract_skills

st.set_page_config(
    page_title="AI Recruitment Dashboard | Akshay Kumar",
    page_icon="🚀",
    layout="wide"
)

# ---------------- SESSION STATE ----------------
if "page" not in st.session_state:
    st.session_state.page = "Resume Screening"
if "results" not in st.session_state:
    st.session_state.results = None
if "job_description" not in st.session_state:
    st.session_state.job_description = ""

# ---------------- CSS ----------------
st.markdown("""
<style>
div.stButton > button {
    background-color: #00ffcc;
    color: black;
    font-weight: 600;
    border-radius: 6px;
    height: 40px;
}
.navbar {
    position: fixed;
    top: 0; left: 0;
    width: 100%; height: 70px;
    background: rgba(255,255,255,0.2);
    backdrop-filter: blur(15px);
    -webkit-backdrop-filter: blur(15px);
    border-bottom: 1px solid rgba(255,255,255,0.3);
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 50px;
    z-index: 9999;
}
.logo {
    font-size: 24px;
    font-weight: 800;
    color: white;
    letter-spacing: 1px;
    animation: glow 3s ease-in-out infinite alternate, float 4s ease-in-out infinite;
}
@keyframes glow {
    from { text-shadow: 0 0 5px rgba(255,255,255,0.5), 0 0 10px rgba(255,255,255,0.4); }
    to   { text-shadow: 0 0 15px rgba(255,255,255,0.9), 0 0 25px rgba(255,255,255,0.7); }
}
@keyframes float {
    0%   { transform: translateY(0px); }
    50%  { transform: translateY(-3px); }
    100% { transform: translateY(0px); }
}
.nav-buttons { display: flex; gap: 10px; }
.nav-buttons div.stButton > button {
    background-color: black !important;
    color: white !important;
    border-radius: 8px;
    padding: 6px 14px;
    font-size: 14px;
    border: none;
    transition: all 0.3s ease;
}
.nav-buttons div.stButton > button:hover {
    background-color: #333 !important;
    transform: translateY(-2px);
}
.main .block-container { padding-top: 100px; }
.main { background: linear-gradient(to right, #0f2027, #203a43, #2c5364); }
h1, h2, h3 { color: #00ffcc; }
.card {
    background-color: #1c1f26;
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.4);
}
.stButton>button { background-color: #00ffcc; color: black; font-size: 16px; border-radius: 8px; }
.stButton>button:hover { background-color: #00ccaa; }
.footer { text-align: center; padding: 15px; color: white; }
</style>
""", unsafe_allow_html=True)

# ---------------- NAVBAR ----------------
nav_left, nav_right = st.columns([6, 4])

with nav_left:
    st.markdown("""
    <div style="padding-top:5px;">
        <h2 style="color:white; margin-bottom:0;">🚀 AK RECRUIT AI</h2>
        <span style="color:#cccccc; font-size:14px;">by Akshay Kumar</span>
    </div>
    """, unsafe_allow_html=True)

with nav_right:
    btn1, btn2, btn3 = st.columns([1, 1, 1], gap="medium")
    with btn1:
        if st.button("Dashboard", use_container_width=True):
            st.session_state.page = "Dashboard"
    with btn2:
        if st.button("Resume Screening", use_container_width=True):
            st.session_state.page = "Resume Screening"
    with btn3:
        if st.button("About", use_container_width=True):
            st.session_state.page = "About"

st.markdown("---")

page = st.session_state.page

# Ensure resumes folder exists
if not os.path.exists("resumes"):
    os.makedirs("resumes")

# ---------------- DASHBOARD ----------------
if page == "Dashboard":

    st.title("🏢 Recruitment Analytics Dashboard")

    if st.session_state.results is not None:
        df = st.session_state.results

        total_resumes = len(df)
        avg_match = round(df["Match %"].mean(), 2)
        top_score = df["Match %"].max()
        top_candidate = df.iloc[0]["Name"]

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("📄 Total Resumes", total_resumes)
        col2.metric("📊 Average Match %", f"{avg_match}%")
        col3.metric("🏆 Top Score", f"{top_score}%")
        col4.metric("🥇 Top Candidate", top_candidate)

        st.markdown("---")
        st.subheader("📈 Candidate Performance Overview")
        fig_bar = px.bar(df, x="Name", y="Match %", color="Match %", text="Match %", title="Candidate Match Ranking")
        fig_bar.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_bar, use_container_width=True)

        st.markdown("---")
        st.subheader("📊 Match Score Distribution")
        fig_hist = px.histogram(df, x="Match %", nbins=10, title="Distribution of Candidate Scores")
        st.plotly_chart(fig_hist, use_container_width=True)

        st.markdown("---")
        st.subheader("🧠 Most Common Matched Skills")
        skill_series = df["Matched Skills"].str.split(", ")
        all_skills = skill_series.explode()
        skill_counts = all_skills.value_counts().reset_index()
        skill_counts.columns = ["Skill", "Count"]
        if not skill_counts.empty:
            fig_skills = px.bar(skill_counts.head(10), x="Skill", y="Count", title="Top 10 Most Matched Skills")
            st.plotly_chart(fig_skills, use_container_width=True)
        else:
            st.info("No skills data available.")

        st.markdown("---")
        st.subheader("📋 Performance Summary")
        high_performers   = len(df[df["Match %"] >= 75])
        medium_performers = len(df[(df["Match %"] >= 50) & (df["Match %"] < 75)])
        low_performers    = len(df[df["Match %"] < 50])
        colA, colB, colC = st.columns(3)
        colA.success(f"High Match (75%+): {high_performers}")
        colB.warning(f"Medium Match (50–74%): {medium_performers}")
        colC.error(f"Low Match (<50%): {low_performers}")

    else:
        st.info("Run Resume Screening first to see analytics.")

# ---------------- RESUME SCREENING ----------------
elif page == "Resume Screening":

    st.title("📄 Resume Screening")

    matcher = UniversalMatcher()

    col1, col2 = st.columns(2)
    with col1:
        uploaded_files = st.file_uploader(
            "Upload Resumes (PDF/DOCX)",
            type=["pdf", "docx"],
            accept_multiple_files=True,
            key="uploaded_files"
        )
    with col2:
        job_description = st.text_area("Enter Job Description", height=200, key="job_description")

    def extract_email(text):
        match = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
        return match[0] if match else "Not Found"

    def extract_phone(text):
        if not text:
            return "Not Found"
        text = text.replace("\n", " ")
        pattern = r'(?:\+91[\-\s]?)?\(?[6-9]\d{4}\)?[\-\s]?\d{5}'
        matches = re.findall(pattern, text)
        cleaned_numbers = []
        for match in matches:
            number = re.sub(r'\D', '', match)
            if len(number) >= 10:
                number = number[-10:]
            if len(number) == 10 and number[0] in "6789":
                cleaned_numbers.append(number)
        return cleaned_numbers[0] if cleaned_numbers else "Not Found"

    def extract_name(text, file_name=None):
        if text:
            lines = text.split("\n")
            for line in lines[:7]:
                line = line.strip()
                if (
                    5 < len(line) < 40 and
                    not any(char.isdigit() for char in line) and
                    "@" not in line and
                    not any(word in line.lower() for word in [
                        "resume", "curriculum", "vitae", "developer",
                        "engineer", "profile", "summary"
                    ])
                ):
                    words = line.split()
                    if 2 <= len(words) <= 3:
                        return line.title()
        if file_name:
            name = os.path.splitext(file_name)[0]
            name = re.sub(r'\b(resume|cv|profile)\b', '', name, flags=re.IGNORECASE)
            name = name.replace("_", " ").replace("-", " ")
            name = " ".join(name.split())
            return name.title()
        return "Unknown Candidate"

    if st.button("🚀 Start Screening"):
        if uploaded_files and st.session_state.job_description:
            results = []
            with st.spinner("Screening resumes..."):
                for file in uploaded_files:
                    save_path = os.path.join("resumes", file.name)
                    with open(save_path, "wb") as f:
                        f.write(file.getbuffer())

                    if file.name.endswith(".pdf"):
                        resume_text = extract_pdf(save_path)
                    else:
                        resume_text = extract_docx(save_path)

                    required_skills = extract_skills(st.session_state.job_description)
                    resume_skills   = extract_skills(resume_text)

                    matched = list(set(required_skills) & set(resume_skills))
                    missing = list(set(required_skills) - set(matched))
                    score   = round((len(matched) / len(required_skills)) * 100, 2) if required_skills else 0

                    results.append({
                        "Name":           extract_name(resume_text, file.name),
                        "File Name":      file.name,
                        "Email":          extract_email(resume_text),
                        "Phone":          extract_phone(resume_text),
                        "Match %":        score,
                        "Matched Skills": ", ".join(matched),
                        "Missing Skills": ", ".join(missing)
                    })

            df = pd.DataFrame(results)
            df = df.sort_values(by="Match %", ascending=False).reset_index(drop=True)
            st.session_state.results = df
        else:
            st.warning("Please upload resumes and enter a job description.")

    if st.session_state.results is not None:
        st.success("✅ Screening Completed!")
        st.subheader("📊 Screening Results")
        st.dataframe(st.session_state.results, use_container_width=True)
        st.download_button(
            "📥 Download Results CSV",
            st.session_state.results.to_csv(index=False),
            file_name="screening_results.csv"
        )

# ---------------- ABOUT ----------------
elif page == "About":

    st.title("👨‍💻 About AK Recruit AI")

    st.markdown("""
    ## 🚀 Product Overview
    **AK Recruit AI** is an intelligent AI-powered resume screening system designed to automate and optimize the recruitment process.

    It helps recruiters:
    - Shortlist candidates faster
    - Match resumes with job descriptions
    - Analyze candidate performance
    - Make data-driven hiring decisions
    """)

    st.markdown("---")
    st.markdown("""
    ## 🔍 Core Features
    - 📄 Automated Resume Parsing (PDF/DOCX)
    - 🧠 AI-Based Skill Matching
    - 📊 Candidate Ranking System
    - 📈 Analytics Dashboard
    - 📬 Email & Phone Extraction
    - 🏆 Top Candidate Identification
    - 📥 Export Results (CSV)
    """)

    st.markdown("---")
    st.markdown("""
    ## 🛠 Technology Stack
    - **Frontend:** Streamlit
    - **Backend:** Python
    - **Skill Matching:** Custom NLP + TF-IDF
    - **Similarity Engine:** Cosine Similarity
    - **Visualization:** Plotly
    - **Data Handling:** Pandas
    """)

    st.markdown("---")
    st.markdown("""
    ## 🏗 System Architecture
    1. Resume Upload
    2. Text Extraction
    3. Text Cleaning
    4. AI Skill Matching
    5. Ranking & Scoring
    6. Analytics Visualization
    """)

    st.markdown("---")
    st.markdown("""
    ## 🔮 Future Enhancements
    - Experience-based weighted scoring
    - Skill gap analysis module
    - Domain classification (AI/Web/Java/ML)
    - Recruiter login system
    - Database integration
    """)

    st.markdown("---")
    st.markdown("""
    ## 👨‍💻 Developer
    **Akshay Kumar** — AI & Python Developer

    🔗 **LinkedIn:**
    <a href="https://www.linkedin.com/in/akshay-kumar-a620b52b2" target="_blank" style="color:#00ffcc; text-decoration:none;">
    linkedin.com/in/akshay-kumar-a620b52b2
    </a>

    AI Recruitment System © 2026
    """, unsafe_allow_html=True)

# ---------------- FOOTER ----------------
st.markdown("""
<div class="footer">
    AI Recruitment System © 2026 | Developed by Akshay Kumar
</div>
""", unsafe_allow_html=True)
