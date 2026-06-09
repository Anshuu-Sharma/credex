# Credex API routes

Base URL: `http://localhost:8000` (or `NEXT_PUBLIC_API_URL` from frontend).

## Health
- `GET /health` — service health check

## Chat (assistant + navigation)
- `POST /api/chat` — chat with assistant; body `{ messages: [{ role, text }] }`; response `{ text, navigate_to? }`

## Onboarding
- `GET /api/onboarding/sectors`
- `GET /api/onboarding/loan-types`
- `POST /api/onboarding/entities` — create entity
- `GET /api/onboarding/entities` — list entities
- `GET /api/onboarding/entities/{entity_id}`
- `PUT /api/onboarding/entities/{entity_id}` — update entity

## Dashboard
- `GET /api/dashboard/entities` — list entities with credit_score, report_snippet, extraction_highlights

## Ingestion
- `POST /api/ingestion/{entity_id}/documents` — upload (multipart: file, doc_type)
- `GET /api/ingestion/{entity_id}/documents`
- `PUT /api/ingestion/{entity_id}/documents/{doc_id}/approve-classification`
- `DELETE /api/ingestion/{entity_id}/documents/{doc_id}`

## Extraction
- `POST /api/extraction/{entity_id}/extract/{doc_id}`
- `POST /api/extraction/{entity_id}/extract-all`
- `GET /api/extraction/{entity_id}/extractions`
- `PUT /api/extraction/{entity_id}/extractions/{extraction_id}`
- `GET /api/extraction/{entity_id}/schemas`
- `POST /api/extraction/{entity_id}/schemas`
- `PUT /api/extraction/{entity_id}/schemas/{schema_id}`
- `POST /api/extraction/{entity_id}/re-extract/{doc_id}`

## Analysis
- `POST /api/analysis/{entity_id}/research`
- `GET /api/analysis/{entity_id}/research`
- `POST /api/analysis/{entity_id}/cross-verify`
- `POST /api/analysis/{entity_id}/score`
- `GET /api/analysis/{entity_id}/score`
- `GET /api/analysis/{entity_id}/peers`
- `POST /api/analysis/{entity_id}/stress`
- `POST /api/analysis/{entity_id}/stress/batch`
- `POST /api/analysis/{entity_id}/score/compare`
- `POST /api/analysis/{entity_id}/swot`
- `GET /api/analysis/{entity_id}/revenue-trend`
- `GET /api/analysis/{entity_id}/cash-flow-velocity`
- `GET /api/analysis/{entity_id}/mock-data`

## Report
- `POST /api/report/{entity_id}/generate`
- `GET /api/report/{entity_id}/preview`
- `GET /api/report/{entity_id}/download`

## Demo
- `POST /api/demo/seed` — seed demo data
