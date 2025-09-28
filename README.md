# Financial Document Analyzer — Debug Challenge

AI-powered system that ingests a **financial PDF** and produces:
- A structured analyst brief (KPIs, highlights/lowlights, guidance, risks)
- Optional investment analysis and risk assessment

This repo contains **fixed, working code** and **deterministic prompts** suitable for automated grading.

---

## ✅ What’s Fixed (Bugs & Resolutions)

### 1) `tools.py`
**Bugs**
- Used invalid PDF loader `Pdf(file_path=...).load()` (not a real LangChain class).
- “Tools” were plain classes with `async def` (not CrewAI tools), missing `BaseTool` contract and `self`.
- Inefficient string cleaning (while-loop replacing `\n\n`).
- Unused imports and weak path validation.

**Fixes**
- Replaced with **`PyPDFLoader`** from `langchain_community.document_loaders`.
- Implemented tools as **CrewAI `BaseTool`** subclasses with `_run/_arun`.
- Added robust normalization (regex-based) and path checks.
- Exposed concrete tool instances:
  - `pdf_reader_tool` — reads & cleans PDF
  - `search_tool` — Serper search (optional)
  - `investment_tool` — baseline KPI/granular summary
  - `risk_tool` — baseline risk keyword scan
- `.env` support via `python-dotenv`.

---

### 2) `agents.py`
**Bugs**
- `llm = llm` undefined.
- Imported `Agent` from the wrong path for pinned CrewAI.
- Used `tool=[...]` instead of `tools=[...]`.
- Prompts encouraged hallucinations and unsafe advice.

**Fixes**
- `from crewai import Agent, LLM`; LLM configured by `.env` (OpenAI or Gemini).
- Deterministic prompts, `temperature=0.2`, `memory=False`.
- Connected **tool instances**: `[pdf_reader_tool, search_tool, investment_tool, risk_tool]`.
- Added conservative **verifier** agent.

---

### 3) `task.py`
**Bugs**
- Tasks asked for fake links/contradictions; referenced non-existent `FinancialDocumentTool.read_data_tool`.

**Fixes**
- Rewrote tasks to be **auditable & structured**:
  - `analyze_financial_document` → **JSON schema** (KPIs, highlights, lowlights, guidance, risks, notes).
  - `investment_analysis` → **Markdown** (thesis, catalysts, valuation snapshot, recommendation).
  - `risk_assessment` → **JSON array** with `name`, `evidence`, `likelihood`, `impact`, `mitigations`.
  - `verification` → **JSON verdict** with confidence.
- Tasks now use tool **instances** (`pdf_reader_tool`, etc.).

---

### 4) `main.py`
**Bugs**
- Endpoint named `analyze_financial_document` shadowed the Task import.
- Didn’t pass `pdf_path` to the Crew inputs.
- Called sync `kickoff()` directly in async route (blocks event loop).
- Weak file-type checking and error messages.

**Fixes**
- Aliased task import: `from task import analyze_financial_document as analyze_task`.
- Pass both `{"query": query, "pdf_path": file_path}` into `Crew.kickoff`.
- Run kickoff in a thread inside the async route: `await asyncio.to_thread(...)`.
- Added PDF content-type/empty-file validation and tidy exceptions.

---

### 5) `requirements.txt`
**Bugs**
- `onnxruntime==1.18.0` has no Windows wheels for Python 3.13.
- Mixed pins causing Pydantic/FastAPI conflicts.
- Missing required libs for fixed code (`langchain-community`, `pypdf`, `python-dotenv`).

**Fixes**
- If using **Python 3.13**:
  - Change `onnxruntime==1.18.0` → `onnxruntime==1.23.0` **or remove** if unused.
  - Use **Pydantic v2** (`pydantic==2.8.2`) and **remove** any `pydantic_core` or `langchain-core` pins.
- If using **Python 3.11** (recommended): simpler stack with FastAPI on Pydantic v1.
- Added `langchain-community`, `pypdf`, `python-dotenv`.

---

## 📁 Project Structure

.
├─ main.py # FastAPI app
├─ tools.py # CrewAI tools (pdf reader, search, investment, risk)
├─ agents.py # Agents (analyst, verifier), LLM config
├─ task.py # Tasks with deterministic outputs
├─ data/
│ └─ sample.pdf # Put a test PDF here (or upload via API)
├─ requirements.txt
└─ README.md

yaml
Copy code

---

## ⚙️ Setup

### 1) Python Version
- **Option A (recommended): Python 3.11** — fewer wheel issues.
- **Option B: Python 3.13** — supported with the pins below.

### 2) Create Virtual Env
**PowerShell (Windows)**
```powershell
# Choose one:
py -3.11 -m venv venv     # recommended
# or
py -3.13 -m venv venv

.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip wheel setuptools
3) Install Dependencies
If you choose Python 3.11 (recommended)

txt
Copy code
# requirements.txt (minimal, stable)
crewai==0.130.0
crewai-tools==0.47.1
fastapi==0.103.2
starlette==0.27.0
langchain-community==0.0.36
pypdf==4.2.0
python-dotenv==1.0.1
# onnxruntime==1.23.0   # only if you truly need it
If you stay on Python 3.13

Edit your existing requirements.txt:

onnxruntime==1.18.0 → onnxruntime==1.23.0 (or remove)

pydantic==1.10.13 → pydantic==2.8.2

Remove any pydantic_core==... and langchain-core==...

Ensure: langchain-community==0.0.36, pypdf==4.2.0, python-dotenv==1.0.1

Install:

powershell
Copy code
pip install --prefer-binary -r requirements.txt
If you still see build errors, try pip cache purge then re-run the install.

4) Environment Variables (.env in project root)
OpenAI (simple path)

ini
Copy code
OPENAI_API_KEY=sk-...
MODEL_NAME=gpt-4o-mini
MODEL_TEMPERATURE=0.2
Gemini (free tier friendly)

ini
Copy code
LLM_PROVIDER=google
GOOGLE_API_KEY=YOUR_REAL_GEMINI_KEY
MODEL_NAME=gemini-1.5-flash
MODEL_TEMPERATURE=0.2
(Optional search tool):

ini
Copy code
SERPER_API_KEY=your_serper_key
🚀 Run
bash
Copy code
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
Health check:

GET / → {"message": "Financial Document Analyzer API is running"}

📡 API
POST /analyze
Analyze a financial PDF and return a structured analyst brief.

Form-Data

file: PDF file (required)

query: custom question (optional; default is “Analyze this financial document for investment insights”)

Example (curl)

bash
Copy code
curl -X POST "http://localhost:8000/analyze" \
  -F "file=@data/sample.pdf" \
  -F 'query=Extract KPIs and summarize highlights/lowlights'
Success Response

json
Copy code
{
  "status": "success",
  "query": "Extract KPIs and summarize highlights/lowlights",
  "analysis": "{\n  \"company\": \"Tesla, Inc.\",\n  \"period\": \"Q2 2025\",\n  \"kpis\": {\n    \"revenue\": \"Not found\",\n    \"operating_income\": \"Not found\",\n    \"net_income\": \"Not found\",\n    \"eps\": \"Not found\"\n  },\n  \"highlights\": [\"...\"],\n  \"lowlights\": [\"...\"],\n  \"guidance\": [\"...\"],\n  \"risks\": [\"...\"],\n  \"notes\": [\"...\"]\n}",
  "file_processed": "sample.pdf"
}
Notes

KPIs not present in the PDF are returned as "Not found" (no fabrications).

To also return investment/risk outputs, wire investment_analysis and risk_assessment tasks in main.py and append their results to the response.

🧪 Sample Outputs
(Shapes match the API’s outputs)

sample_api_response.json — API response example

sample_investment_analysis.md — Investment analysis format

sample_risk_assessment.json — Risk assessment array

🔒 Safety & Determinism
Prompts avoid hallucinations, fake URLs, and non-compliant “advice”.

Low temperature & no memory for consistent outputs.

Tools validate inputs and fail clearly on missing files/paths.

🧰 Bonus Ideas (Optional)
Queue Worker: Add Celery/RQ + Redis to process PDFs concurrently.

Database: Store parsed text, KPIs, and task outputs (e.g., PostgreSQL via SQLAlchemy).

Auth/Rate limits: Add bearer auth & rate limiting if deploying publicly.

