# HRMS AI — Resume Screening & Candidate Copilot

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-green.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-red.svg)](https://streamlit.io/)
[![Groq](https://img.shields.io/badge/LLM-Groq-orange.svg)](https://groq.com/)

HRMS AI is an AI-assisted recruitment workspace that helps hiring teams process PDF resumes, compare candidates with a job description, rank applicants using an ATS-style score, explore recruitment analytics, and ask candidate-specific questions through an AI copilot.

The project contains two connected interfaces:

- **Streamlit web application** — a recruiter-friendly UI for screening, ranking, analytics, chat, CSV export, and theme selection.
- **FastAPI backend** — REST endpoints for resume screening and candidate-grounded chatbot interactions.

> **Important:** The generated ATS score is a decision-support feature. It should be reviewed by human recruiters and should not be used as the sole basis for hiring decisions.

---

## Table of Contents

- [Project Purpose](#project-purpose)
- [Key Features](#key-features)
- [How the System Works](#how-the-system-works)
- [ATS Scoring Model](#ats-scoring-model)
- [Application Pages](#application-pages)
- [Project Architecture](#project-architecture)
- [Project Structure](#project-structure)
- [Technology Stack](#technology-stack)
- [Installation](#installation)
- [Environment Configuration](#environment-configuration)
- [Running the Application](#running-the-application)
- [REST API](#rest-api)
- [Using the Resume Screener](#using-the-resume-screener)
- [Analytics and Export](#analytics-and-export)
- [Candidate Copilot](#candidate-copilot)
- [Screening Output](#screening-output)
- [Session and Data Handling](#session-and-data-handling)
- [Troubleshooting](#troubleshooting)
- [Limitations](#limitations)
- [Future Enhancements](#future-enhancements)
- [License](#license)

---

## Project Purpose

Recruiters often need to review many resumes against one or more job requirements. Manual review can be slow and inconsistent. HRMS AI reduces the initial screening workload by:

1. Accepting multiple PDF resumes in one batch.
2. Extracting readable text from each PDF.
3. Sending the resume and target job description to a Groq-hosted LLM.
4. Generating a structured score, skill comparison, experience information, education information, and recommendation.
5. Sorting candidates from the highest score to the lowest score.
6. Providing analytics to identify common matched and missing skills.
7. Grounding chatbot answers in the selected candidate's resume and screening result.

The system is designed for **resume triage and recruiter productivity**, not fully automated hiring.

---

## Key Features

### Resume Screening

- Batch upload of multiple PDF resumes.
- PDF text extraction with `PyPDF2`.
- Comparison against a free-text job description.
- Structured 0–100 ATS score.
- Automatic candidate ranking.
- Identification of matched and missing skills.
- Candidate name, experience, education, strengths, summary, and recommendation extraction.
- Processing status and clear validation errors.
- Pagination for large result sets.

### Analytics Dashboard

- Total screened candidate count.
- Average and highest ATS scores.
- Strong-match count.
- Horizontal ranking chart for top candidates.
- Match-tier distribution chart.
- Frequency tables for matched skills.
- Frequency tables for missing skills.
- Complete ranked candidate matrix.

### Candidate Copilot

- Candidate selection from the screening results.
- Chat history scoped to the selected candidate.
- Suggested recruiter questions.
- Candidate-grounded answers using resume text, job description, ATS score, matched skills, missing skills, experience, and education.
- Short conversational history passed into the prompt.
- Ability to clear the conversation or switch candidates.

### Web Experience

- Top navigation for Home, Resume Screener, Analytics, and Candidate Chat.
- Light and dark appearance themes.
- Configurable result-page size.
- Session reset controls.
- CSV export of ranked screening results.
- Responsive Streamlit components.

---

## How the System Works

```text
Recruiter enters job description
              │
              ▼
Recruiter uploads PDF resumes
              │
              ▼
Streamlit sends PDFs and job description to the resume service
              │
              ▼
PyPDF2 extracts text from each PDF
              │
              ▼
The screening service creates an ATS prompt
              │
              ▼
Groq model: openai/gpt-oss-120b analyzes the resume
              │
              ▼
JSON result is parsed and validated loosely
              │
              ▼
Successful candidates are sorted by descending ATS score
              │
              ▼
Streamlit displays ranked cards, analytics, CSV export, and chat context
```

For chatbot interactions:

```text
Candidate selected
      │
      ▼
Resume + job description + ATS fields form the context
      │
      ▼
Recruiter question and recent chat history are added
      │
      ▼
Groq model generates a response
      │
      ▼
Answer is shown in the candidate chat interface
```

---

## ATS Scoring Model

The screening prompt asks the LLM to evaluate each candidate on a 0–100 scale using the following weighting:

| Area | Weight | What is evaluated |
|---|---:|---|
| Skills | 40% | Coverage and relevance of skills compared with the job description |
| Experience | 30% | Job relevance and years of experience |
| Education | 15% | Degree, qualification, or certification alignment |
| Overall profile | 15% | General quality and completeness of the candidate profile |

The application also divides scores into UI match tiers:

| Score Range | Match Tier |
|---:|---|
| 80–100 | Strong match |
| 60–79 | Good match |
| 40–59 | Fair match |
| 0–39 | Not suitable |

The model's result is expected to be JSON. If the response cannot be extracted as valid JSON or contains an analysis error, that resume is skipped from the ranked Streamlit results.

---

## Application Pages

### Home

Provides the application overview, animated ATS preview, and quick links for starting a screening run.

### Resume Screener

The main recruiter workflow:

1. Enter the target job description.
2. Upload one or more PDF resumes.
3. Start batch analysis.
4. Review ranked candidate cards.
5. Change the number of results per page.
6. Download a CSV report or clear the current results.

### Analytics

Displays batch-level recruitment metrics, ATS score charts, match-tier distribution, matched-skill frequency, missing-skill frequency, and a candidate matrix.

The Analytics page is populated only after at least one resume is successfully screened.

### Candidate Copilot

Allows the recruiter to:

- Select a screened candidate.
- View ATS score and experience summary.
- Choose a suggested question.
- Enter a custom question.
- Review chat history.
- Switch between candidates.
- Clear a candidate conversation.

---

## Project Architecture

```text
HRMS AI
├── Streamlit frontend
│   ├── Navigation and theme management
│   ├── Resume upload and job description UI
│   ├── Ranked results and pagination
│   ├── Analytics and charts
│   └── Candidate chat interface
│
├── FastAPI backend
│   ├── Health and root endpoints
│   ├── Batch screening endpoint
│   └── Chatbot endpoints
│
├── Service layer
│   ├── PDF text extraction
│   ├── Screening prompt construction
│   ├── Candidate result parsing
│   ├── Chat prompt construction
│   └── Suggested question management
│
└── LLM integration layer
    └── Groq ChatGroq model: openai/gpt-oss-120b
```

The Streamlit application can call the service layer directly. The FastAPI application exposes similar functionality through HTTP endpoints.

---

## Project Structure

```text
Project/
├── api/
│   └── main.py                 # FastAPI application and REST endpoints
├── core/
│   └── llm/
│       ├── screening_llm.py    # Groq model instance for screening
│       └── chatbot_llm.py      # Groq model instance for chat
├── frontend/
│   ├── app.py                  # Streamlit entry point and navigation
│   ├── ui_helpers.py           # Session, theme, badges, cards, and footer helpers
│   └── app_pages/
│       ├── home.py             # Home/overview page
│       ├── screener.py         # Resume upload and ranking workflow
│       ├── analytics.py        # Charts and candidate metrics
│       └── chat.py             # Candidate-grounded chat interface
├── services/
│   ├── resume_scanner.py       # PDF extraction and ATS analysis
│   └── chat_assistant.py       # Chat prompts and chatbot responses
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation
```

---

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend API | FastAPI |
| ASGI server | Uvicorn |
| LLM orchestration | LangChain and `ChatGroq` |
| AI model | `openai/gpt-oss-120b` via Groq |
| PDF processing | PyPDF2 |
| Data processing | Pandas and NumPy |
| Charts | Plotly and Streamlit ECharts |
| Environment variables | python-dotenv |
| API request handling | Requests/Pydantic |

---

## Installation

### Prerequisites

- Python 3.8 or later.
- A Groq API key.
- Internet access for Groq model requests.
- PDF resumes containing selectable text. Image-only or scanned PDFs may not extract usable text.

### 1. Open the project directory

```powershell
cd "c:\Users\anura\OneDrive\Desktop\Project"
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install langchain-groq
```

`langchain-groq` is required because both LLM modules import `ChatGroq`; install it even if it is not already present in `requirements.txt`.

### 4. Create the environment file

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Do not commit real API keys to GitHub or share them publicly.

---

## Environment Configuration

The application loads environment variables from the project-root `.env` file.

| Variable | Required | Purpose |
|---|---:|---|
| `GROQ_API_KEY` | Yes | Authentication for both resume-screening and chatbot model calls |

The LLM modules use:

- Model: `openai/gpt-oss-120b`
- Screening temperature: configurable per call; default path uses 0.3 for analysis.
- Chatbot temperature: configurable per call; default path uses 0.5 for responses.

---

## Running the Application

You can run the Streamlit UI and FastAPI backend separately.

### Option A: Run Streamlit UI

```powershell
streamlit run frontend/app.py
```

Open:

- UI: `http://localhost:8501`

### Option B: Run FastAPI backend

```powershell
python api/main.py
```

Open:

- API root: `http://localhost:8000/`
- Health: `http://localhost:8000/health`
- Swagger documentation: `http://localhost:8000/docs`
- ReDoc documentation: `http://localhost:8000/redoc`

### Option C: Run both locally

Use one terminal for the API:

```powershell
python api/main.py
```

Use a second terminal for Streamlit:

```powershell
streamlit run frontend/app.py
```

The current Streamlit pages call the local Python service classes directly rather than making HTTP requests to FastAPI.

---

## REST API

### Root

```http
GET /
```

Returns the API status, version, and available endpoint names.

### Health check

```http
GET /health
```

Returns a basic service health status.

### Screen resumes

```http
POST /api/resume/screen
```

Multipart form fields:

| Field | Type | Required | Description |
|---|---|---:|---|
| `resumes` | PDF files | Yes | One or more PDF resume uploads |
| `job_description` | Text | Yes | Target job requirements |

Example using `curl`:

```powershell
curl.exe -X POST "http://localhost:8000/api/resume/screen" `
  -F "job_description=Python developer with FastAPI experience" `
  -F "resumes=@C:\resumes\candidate-one.pdf" `
  -F "resumes=@C:\resumes\candidate-two.pdf"
```

Only PDF files are accepted by the endpoint; successful results are sorted by ATS score in descending order.

### Suggested questions

```http
GET /api/chatbot/questions
```

Returns a list of recommended recruiter questions.

### Ask the chatbot

```http
POST /api/chatbot/ask
```

Form fields:

| Field | Type | Required | Description |
|---|---|---:|---|
| `question` | Text | Yes | Recruiter question |
| `candidate_name` | Text | Yes | Candidate name |
| `resume_text` | Text | Yes | Extracted resume text |
| `job_description` | Text | Yes | Target job description |
| `ats_score` | Integer | Yes | ATS score from screening |
| `matched_skills` | Text | No | Comma-separated matched skills |
| `missing_skills` | Text | No | Comma-separated missing skills |
| `experience_years` | Text | No | Extracted experience |
| `education` | Text | No | Extracted education |

Example:

```powershell
curl.exe -X POST "http://localhost:8000/api/chatbot/ask" `
  -F "question=What are this candidate's key strengths?" `
  -F "candidate_name=Example Candidate" `
  -F "resume_text=Python and FastAPI experience with five years in backend development." `
  -F "job_description=Python backend developer with FastAPI experience" `
  -F "ats_score=82" `
  -F "matched_skills=Python,FastAPI" `
  -F "missing_skills=Docker" `
  -F "experience_years=5" `
  -F "education=Bachelor's degree"
```

---

## Using the Resume Screener

1. Open the **Screen resumes** page.
2. Enter a detailed, realistic job description.
3. Upload one or more text-readable PDF resumes.
4. Select **Analyze resumes**.
5. Wait for each resume to be processed.
6. Review the ranked shortlist.
7. Open the candidate copilot to ask follow-up questions.
8. Review aggregate data in **Analytics**.
9. Export the ranked result table as CSV.

For more consistent matching, include:

- Job title.
- Required skills.
- Preferred skills.
- Minimum experience.
- Education requirements.
- Responsibilities.
- Tools or technologies.

---

## Analytics and Export

After screening, the Analytics page shows:

- Candidate totals.
- Mean ATS score.
- Highest ATS score.
- Strong-match count.
- Top candidate rankings.
- Match-tier proportions.
- Common matched skills.
- Common missing skills.
- A full candidate summary table.

The **Download CSV report** button exports rank, name, score, experience, education, matched skills, missing skills, recommendation, and filename. Exporting does not include the complete resume text.

---

## Candidate Copilot

The copilot answer is built from:

- Candidate name.
- Resume text.
- Target job description.
- ATS score.
- Matched skills.
- Missing skills.
- Experience.
- Education.
- The latest conversation context.

Its prompt directs the model to answer honestly, avoid assumptions, and state when information is missing. The chatbot interface retains conversation history only for the current Streamlit session and candidate context.

Example questions include:

- Why is this candidate a good match?
- Tell me about their work experience.
- What projects have they worked on?
- What skills are missing?
- What are the weak points?
- Should we interview this candidate?

---

## Screening Output

A normal successful result contains fields similar to:

```json
{
  "success": true,
  "candidate_name": "Example Candidate",
  "ats_score": 82,
  "matched_skills": ["Python", "FastAPI", "SQL"],
  "missing_skills": ["Docker", "Kubernetes"],
  "experience_years": 5,
  "education": "BSc in Computer Science",
  "key_strengths": ["Backend development", "API design"],
  "recommendation": "Strong Match",
  "summary": "Brief candidate summary",
  "resume_text": "Extracted PDF text",
  "filename": "candidate.pdf"
}
```

The exact values depend on the LLM response and quality of the resume and job description.

---

## Session and Data Handling

- Streamlit stores screening results in `st.session_state` for the current browser session.
- Candidate chat history is kept in session state.
- Switching candidates resets chat history for that candidate context.
- The sidebar can reset all screening and chat data.
- Screened resume text is sent to the Groq API as part of prompts.
- The project does not currently include a database or persistent applicant storage.
- Refreshing or closing the Streamlit session may remove unsaved results and chat history.

Recruiters handling sensitive resume information should review privacy, retention, and API-provider policies before production use.

---

## Troubleshooting

### `GROQ_API_KEY not found`

- Confirm that `.env` is in the project root.
- Confirm the variable is named exactly `GROQ_API_KEY`.
- Restart the application after changing `.env`.

### `ModuleNotFoundError: langchain_groq`

Install the provider package:

```powershell
pip install langchain-groq
```

### No results returned

- Check that uploaded PDFs contain readable text.
- Confirm that the Groq API key is valid.
- Review terminal logs for model or JSON parsing errors.
- Ensure the job description is not empty.

### PDF text extraction fails

- Avoid image-only or scanned PDFs or OCR them first.
- Try re-saving the PDF using a standard PDF generator.
- Confirm that the file is not password protected or corrupted.

### Streamlit page layout or ECharts does not appear correctly

- Update Streamlit:

```powershell
python -m pip install --upgrade streamlit
```

- Restart Streamlit after dependency or code updates.
- Clear browser cache or refresh the page.

### Invalid model response

The screening service asks for JSON, but LLM output can occasionally include invalid formatting. The code attempts to extract the first JSON object before parsing. Retrying the screening run may improve output consistency.

---

## Limitations

- Scoring quality depends on the selected LLM and prompt response.
- PDF text extraction may lose formatting or fail on image-only resumes.
- Recommendations can reflect bias present in a model or job description.
- Screening is not a legally compliant or auditable hiring decision system by itself.
- Chatbot answers are limited to the resume text available in the prompt.
- The current API can expose all origins because CORS uses `allow_origins=["*"]`.
- There is no authentication or authorization layer for the API.
- No database, access-control system, audit log, or persistent storage is implemented.
- There is no automated test suite in the current project structure.
- Bulk processing is sequential rather than parallel.
- Resume content and prompts are sent to an external Groq API.

---

## Future Enhancements

Potential production improvements include:

- Persistent database for candidates and screening history.
- Authentication and role-based access control.
- Configurable and explainable scoring weights.
- OCR support for scanned PDF resumes.
- DOCX and plain-text resume support.
- Structured skills database and synonym matching.
- Bias and fairness audits.
- Background job queues for batch processing.
- Improved JSON schema validation and retry handling.
- Caching for repeated model queries.
- Unit and integration tests.
- Docker deployment and CI/CD pipelines.
- Audit logs and compliance controls.
- Human-in-the-loop override and recruiter notes.

---

## License

License terms should be specified before redistributing this project. If the repository does not include a license file, use all third-party models and libraries according to their own terms and obtain explicit authorization before commercial use.
