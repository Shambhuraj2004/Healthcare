# HealthAssist AI — academic prototype

React + FastAPI + IBM watsonx.ai educational assistant for asthma and diabetes topics, with PDF text Q&A.

## Safety boundary
This is not a medical device or clinical decision-support system. It does not diagnose, prescribe, calculate doses, or modify treatment. The emergency phrase check is incomplete and is not a reliable triage system. Do not use real patient records or identifiable information. Real-world use requires clinical, privacy, security, legal and regulatory review.

## Setup
Requires Python 3.11+, Node.js 20+, Docker (optional), and IBM watsonx.ai API key, project ID and region endpoint.

Copy `.env.example` to `.env` in repository root and enter credentials. Never put the IBM API key in frontend code or commit `.env`. Verify the chosen model is available to your watsonx project and region.

## Run
```bash
docker compose up --build
```
Open http://localhost:8081. Backend health: http://localhost:8000/api/health.

Without Docker: in `backend/`, create/activate a venv, `pip install -r requirements.txt`, ensure `.env` values are exported or copy root `.env` into `backend/`, then `uvicorn app.main:app --reload --port 8000`. In `frontend/`, run `npm install` and `npm run dev`.

## Tests
From `backend/`: `pip install -r requirements.txt` then `pytest -q`. Tests cover a few safety phrases and API validation only; they are not clinical validation.

## PDF Q&A
Accepts text-based PDFs up to 8 MB and extracts up to 30 pages in memory. Scanned PDFs are not supported. This is basic document-grounded Q&A, not a production vector RAG system. Avoid sensitive or identifiable records.

## IBM Cloud Code Engine deployment
Deploy the backend and frontend as separate Code Engine applications from their respective Dockerfiles. Set backend env vars `WATSONX_API_KEY`, `WATSONX_PROJECT_ID`, `WATSONX_URL`, `WATSONX_MODEL_ID`, and `FRONTEND_ORIGIN` to the deployed frontend origin. Frontend Nginx proxies `/api` to service name `backend`; for separate Code Engine apps, change this upstream to the backend's reachable HTTPS URL and rebuild. Store credentials using Code Engine secret/environment references, not source files. Set container ports to 8080 (backend) and 80 (frontend). Verify `/api/health` after deployment. See IBM's current Code Engine docs for current console workflow and pricing.

## Production-readiness checklist
Add authentication and role-based access, privacy consent, encryption, audit and deletion controls, rate limiting, clinician-reviewed/versioned source material, source citations, robust prompt-injection defenses, monitoring, security testing, and regulatory review. Have qualified clinicians validate all content and escalation flows. Do not claim the keyword emergency detector is comprehensive.
