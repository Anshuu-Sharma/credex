# 🏦 Credex (Intelli-Credit Decisioning Engine)

## 📌 Overview
**Credex** (marketed as Intelli-Credit) is an AI-powered, high-performance corporate credit risk assessment platform. It automates the generation of regulatory Credit Appraisal Memos (CAM) for lenders by integrating structured financial filings (GSTR returns, ITR statements, bank logs, MCA records) and unstructured news/legal files. 

It features a custom scoring model that combines quantitative ML card scores with qualitative primary-due-diligence sentiment overlays. The system supports custom stress-testing simulations (e.g., modeling revenue and rate shocks on a borrower's digital twin), peer comparisons, SWOT generation, and real-time financial tracking.

## ✨ Core Features
- **Multimodal Document Parsing**: Implemented extraction flows that process financial PDFs, applying **LayoutLMv3** classification for document types, **table-transformer** to parse rows/columns, and **GOT-OCR2_0** for dense text extraction.
- **Explainable Machine Learning (SHAP Overlay)**: Interfaced the credit scorecard with model explanations using `shap.KernelExplainer`, calculating exact marginal contributions of features to dynamically generate readable narrative briefs.
- **Financial Digital Twin & Stress Testing**: Developed stress-testing routers that apply mathematical revenue drops or interest rate hikes to extracted balance sheets, computing stressed debt service coverage (DSCR) and interest coverage (ICR) ratios.
- **Cryptographic Fraud Analysis**: Runs reconciliation checks (e.g., reconciling bank credit records against GSTR-1 filings to identify tax divergence).
- **Financial Sentiment Analysis**: Uses the **ProsusAI/finbert** model to generate accurate, context-aware financial sentiment scores for extracted texts and news.
- **Asynchronous Task Queue**: Leverages **Celery** and **Redis** to offload heavy OCR and Machine Learning extraction tasks from the main event loop, ensuring a non-blocking API.

## 🛠️ Tech Stack
- **Frontend App**: React 18, Next.js, TypeScript, Tailwind CSS, Recharts (Radar scorecards, stress delta waterfalls)
- **Backend API**: Python 3.11, FastAPI (Asynchronous Uvicorn server), SQLAlchemy Async, Pydantic v2
- **Database / Cache**: PostgreSQL / SQLite, Redis (Upstash / Local)
- **Task Orchestration**: Celery
- **AI & NLP**: 
  - Google Gemini API / Anthropic Claude API
  - Hugging Face Models (`microsoft/table-transformer`, `microsoft/layoutlmv3-base`, `stepfun-ai/GOT-OCR2_0`, `ProsusAI/finbert`)
  - SHAP (SHapley Additive exPlanations)

## 🏗️ System Architecture
1. **Document Upload**: Users upload financial PDFs and images to the system via the React frontend.
2. **Classification**: `LayoutLMv3` classifies the document (e.g., Annual Report, Bank Statement).
3. **Async Extraction (Celery)**: The heavy OCR and table extraction tasks (`GOT-OCR2_0` & `table-transformer`) are pushed to a Redis broker. A Celery worker processes these and saves the extracted tabular data to the database.
4. **Scoring & Explainability**: The extracted metrics (like ICR, EBITDA margin, D/E ratio) are run through the heuristic credit scorecard. The `shap` explainer evaluates the feature impact and appends human-readable insights.
5. **Dashboard Presentation**: The frontend polls for updates and visualizes the structured data, radar scorecards, and SHAP narratives.

## 🚀 Getting Started

### Prerequisites
- Node.js 18+
- Python 3.11+
- Redis Server
- API Keys: Google Gemini (or Anthropic Claude)

### 1. Start Redis
Ensure you have a Redis instance running locally on `localhost:6379`.
```bash
# Example using Docker
docker run -d -p 6379:6379 redis
```

### 2. Backend Setup
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
Copy `.env.example` to `.env` and fill in your API keys (`GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, and ensure `REDIS_URL` points to your Redis instance).

### 3. Run Backend Servers
You'll need two terminal windows for the backend:

**Terminal A (FastAPI Server):**
```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

**Terminal B (Celery Worker):**
```bash
cd backend
source .venv/bin/activate
celery -A app.worker.celery_app worker --loglevel=info
```

### 4. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
The frontend will be available at `http://localhost:3000`.

---
*Developed as an AI-powered enterprise FinTech application.*
