import os
import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader
from google import genai
from google.genai import types

# 1. Load environment variables
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

# 2. Page Configuration & Dark Tech Network UI Styling
st.set_page_config(
    page_title="Job Portal",
    page_icon="📄",
    layout="wide"
)

st.markdown("""
<style>
    /* Dark Tech Network Background */
    .stApp {
        background: radial-gradient(circle at 15% 20%, rgba(16, 42, 67, 0.92), rgba(7, 15, 28, 0.98)),
                    url("https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1920&q=80");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        color: #f0f4f8;
    }

    /* Clean Header Spacing */
    .block-container {
        padding-top: 2.5rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }

    /* Main Title & Subtitle */
    .main-title {
        font-size: 2.3rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 0.2rem;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .sub-title {
        font-size: 0.95rem;
        color: #9fb3c8;
        margin-bottom: 1.5rem;
    }

    /* Section Headings */
    .section-header {
        font-size: 1.35rem;
        font-weight: 600;
        color: #ffffff;
        margin-bottom: 0.3rem;
    }

    /* Input Boxes & Uploader Dark Styling */
    [data-testid="stFileUploader"] section {
        background-color: rgba(15, 23, 42, 0.75);
        border: 1px dashed rgba(56, 189, 248, 0.45);
        border-radius: 10px;
    }
    .stTextArea textarea {
        background-color: rgba(15, 23, 42, 0.85) !important;
        color: #f8fafc !important;
        border: 1px solid rgba(56, 189, 248, 0.35) !important;
        border-radius: 10px !important;
    }

    /* Full-Width Cyan Action Button */
    div.stButton > button:first-child {
        width: 100%;
        background: linear-gradient(90deg, #00e5ff 0%, #38bdf8 100%);
        color: #04101e;
        font-weight: 700;
        font-size: 1rem;
        border: none;
        border-radius: 8px;
        padding: 0.65rem 1.2rem;
        margin-top: 0.8rem;
        margin-bottom: 0.8rem;
        transition: all 0.2s ease;
    }
    div.stButton > button:first-child:hover {
        background: linear-gradient(90deg, #38bdf8 0%, #7dd3fc 100%);
        box-shadow: 0 0 18px rgba(0, 229, 255, 0.45);
        color: #020813;
    }

    /* Result Card Styling */
    .result-card {
        background-color: rgba(15, 23, 42, 0.88);
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-radius: 12px;
        padding: 1.5rem;
        margin-top: 1rem;
        color: #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)

# 3. Helper Function: Extract Text from PDF
def extract_pdf_text(uploaded_file) -> str:
    reader = PdfReader(uploaded_file)
    extracted = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            extracted.append(page_text)
    return "\n".join(extracted).strip()

# 4. Helper Function: Fast-Fail Gemini Analysis with Model Fallback
def analyze_resume(resume_text: str, job_description: str) -> str:
    if not API_KEY:
        raise ValueError("GEMINI_API_KEY not found in .env file.")

    # Enforce 20-second (20,000 ms) timeout per model so requests never hang for minutes
    client = genai.Client(
        api_key=API_KEY,
        http_options=types.HttpOptions(timeout=20000)
    )

    prompt = f"""
You are an expert technical recruiter and ATS evaluator. Compare the candidate's resume against the job description below.

Provide a structured evaluation with these exact sections:
1. **Match Score:** Give a score out of 100 (e.g., **82 / 100**) with a 1-sentence verdict.
2. **Matching Skills & Strengths:** Bullet points of skills/projects in the resume that fit the role.
3. **Missing Keywords & Skill Gaps:** Bullet points of requirements in the JD missing or weak in the resume.
4. **Actionable Resume Improvements:** 3 specific edits to boost the match score.
5. **Likely Interview Questions:** 3 tailored technical/behavioral questions based on this JD and resume.

---
RESUME:
{resume_text}

---
JOB DESCRIPTION:
{job_description}
"""

    # Priority-ordered active fast models (avoids deprecated 2.5-flash routing delays)
    models_to_try = [
        "gemini-4-hydrogen",
        "gemini-3.5-flash-lite",
        "gemini-3.8-flash",
    ]

    last_error = None
    status_placeholder = st.empty()

    for model_name in models_to_try:
        try:
            with st.spinner(f"Analyzing your resume against the job using `{model_name}`..."):
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
            status_placeholder.empty()
            if response and response.text:
                return response.text
        except Exception as e:
            last_error = e
            status_placeholder.warning(
                f"`{model_name}` took too long or is busy. Switching to backup model..."
            )

    status_placeholder.empty()
    raise RuntimeError(
        f"All models are currently busy or timed out. Please try again in a few seconds. (Details: {last_error})"
    )

# 5. UI Layout
st.markdown('<div class="main-title">📄 AI Resume & Job Matcher</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-title">Evaluate resumes against any job description, pinpoint missing skills, and prep for the interview.</div>',
    unsafe_allow_html=True
)
st.divider()

col1, col2 = st.columns(2, gap="large")

with col1:
    st.markdown('<div class="section-header">1. Upload Resume</div>', unsafe_allow_html=True)
    uploaded_resume = st.file_uploader(
        "Upload your Resume (PDF only)",
        type=["pdf"]
    )

with col2:
    st.markdown('<div class="section-header">2. Job Description</div>', unsafe_allow_html=True)
    job_desc = st.text_area(
        "Paste the Job Description here",
        height=155,
        placeholder="Paste the full job requirements, responsibilities, and skills..."
    )

analyze_clicked = st.button("🚀 Check Match")

# 6. Execution & Output Rendering
if analyze_clicked:
    if not uploaded_resume:
        st.error("Please upload your resume (PDF) first.")
    elif not job_desc.strip():
        st.error("Please paste a job description first.")
    else:
        try:
            resume_content = extract_pdf_text(uploaded_resume)
            if not resume_content:
                st.error("Could not extract text from this PDF. Make sure it is not a scanned image PDF.")
            else:
                analysis_result = analyze_resume(resume_content, job_desc)
                st.markdown('<div class="result-card">', unsafe_allow_html=True)
                st.markdown(analysis_result)
                st.markdown('</div>', unsafe_allow_html=True)
        except Exception as err:
            st.error(f"Analysis failed: {err}")