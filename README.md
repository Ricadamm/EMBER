# EMBER - Early Monitoring of Behavioral Exploitation Risks

EMBER is an AI-powered web platform that detects emotionally manipulative cyber threats like phishing, scams, misinformation, and deepfakes. Unlike traditional detectors, it analyzes both technical indicators and psychological manipulation techniques to produce an explainable risk score.

## What It Does

- Classifies text content (emails, chats, news articles) as phishing, scam, social engineering, misinformation, or safe
- Detects emotional manipulation signals like fear, urgency, greed, and financial pressure
- Identifies persuasion tactics such as authority, scarcity, and curiosity
- Checks uploaded images for AI-generated or deepfake artifacts
- Combines all signals into a single risk score (0 to 100)
- Explains why the content is suspicious in plain language
- Gives users practical recommendations on what to do

## Project Structure

```
EMBER/
├── backend/
│   ├── main.py                 # FastAPI entry point
│   ├── requirements.txt
│   ├── .env.example
│   ├── core/
│   │   ├── config.py           # App settings
│   │   └── models.py           # Request/response schemas
│   ├── routers/
│   │   ├── text_analysis.py    # POST /api/v1/analyze/text
│   │   ├── image_analysis.py   # POST /api/v1/image/deepfake
│   │   └── history.py          # GET /api/v1/history
│   └── services/
│       ├── text_classifier.py  # DistilBERT phishing classifier
│       ├── emotion_detector.py # RoBERTa emotion detection
│       ├── deepfake_detector.py# EfficientNet-B4 deepfake model
│       └── risk_engine.py      # Risk fusion formula
│
├── frontend/
│   ├── app/
│   │   └── page.tsx            # Main page
│   └── lib/
│       └── types.ts            # TypeScript types
│
└── database/
    └── schema.sql              # Supabase / PostgreSQL schema
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js, React, TailwindCSS, Chart.js |
| Backend | FastAPI (Python) |
| Database | Supabase (PostgreSQL) |
| AI Models | HuggingFace Transformers, DistilBERT, RoBERTa |
| Image AI | EfficientNet-B4 |
| Deployment | Vercel (frontend), Render (backend) |

## Risk Scoring Formula

```
Risk Score (0-100) =
    0.30 x phishing probability
  + 0.20 x emotion manipulation index
  + 0.25 x (1 - source credibility)
  + 0.25 x deepfake confidence
```

| Score | Level |
|-------|-------|
| 0-19 | Safe |
| 20-39 | Low |
| 40-59 | Medium |
| 60-74 | High |
| 75-100 | Critical |

## Setup

### Backend
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in your keys
python main.py
# API at http://localhost:8000
# Docs at http://localhost:8000/docs
```

### Frontend
```bash
cd frontend
npm install
# Set NEXT_PUBLIC_API_URL=http://localhost:8000 in .env.local
npm run dev
# App at http://localhost:3000
```

### Database
Run `database/schema.sql` in the Supabase SQL editor.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/analyze/text` | Analyze text content |
| POST | `/api/v1/image/deepfake` | Analyze image for deepfake |
| GET | `/api/v1/history/` | Get scan history |
| DELETE | `/api/v1/history/{scan_id}` | Delete a scan |
| GET | `/health` | Health check |

## Team

| Member | Role |
|--------|------|
| Member 1 | AI Models |
| Member 2 | Backend |
| Member 3 | Frontend |
| Member 4 | Integration and Testing |
