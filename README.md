# AI Resume & Job Matcher

I built this web app using Python, Streamlit, and the Google Gemini API to help job seekers quickly check how well their resume matches a specific job description.

## What It Does
- **Reads PDF Resumes:** Extracts text directly from uploaded PDF files using `pypdf` and alerts you if the file has no readable text.
- **Smart Match Feedback:** Compares your resume with the job description to give a score out of 100, points out missing skills, and suggests quick resume improvements along with practice interview questions.
- **Backup Model Switching:** If the main Gemini model is overloaded or throws a 503 error, the app automatically tries backup models so it doesn't crash mid-check.
- **Save Your Results:** Lets you download the full feedback report as a `.txt` file with one click.

## Built With
- Python & Streamlit
- Google Gemini API (`google-genai`)
- `pypdf` & `python-dotenv`
