# AI Feedback System

This repository contains a **production-style AI feedback system**

---
The system demonstrates:
- Prompt-driven LLM usage
- Backend-first API design
- Persistent storage
- Real web dashboards 
- End-to-end deployment readiness

---

## 📌 Project Overview

The application consists of **two dashboards** backed by a shared FastAPI backend and PostgreSQL database:

### 1. User Dashboard (Public)
- Users select a star rating (1–5)
- Write a short review
- Submit feedback
- Receive an **AI-generated response** in real time

### 2. Admin Dashboard (Internal)
- View all submitted reviews
- See:
  - User rating
  - User review
  - AI-generated summary
  - AI-recommended actions
- Data persists across refreshes

All AI logic is handled **server-side** using an LLM served by **Groq** (`openai/gpt-oss-20b` by default).

---

## 🧱 Tech Stack

### Backend
- **FastAPI**
- **PostgreSQL** (Render)
- **SQLAlchemy**
- **Pydantic**
- **Groq API** (LLM)

### Frontend
- HTML
- CSS
- JavaScript


### Deployment
- Backend: Render
- Frontend: Netlify (`netlify.toml` publishes `frontend/`)

---

## 📁 Project Structure

```
ai-feedback-system/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app: CORS, routers, /health, local dashboard serving
│   │   ├── config.py          # settings from env / backend/.env
│   │   ├── db.py              # engine, session, get_db dependency
│   │   ├── models.py          # SQLAlchemy models
│   │   ├── schemas.py         # Pydantic request/response schemas
│   │   ├── api/
│   │   │   └── reviews.py     # HTTP routes (thin)
│   │   └── services/
│   │       ├── reviews.py     # create/list reviews
│   │       └── llm.py         # Groq prompt + JSON parsing/normalising
│   ├── scripts/
│   │   └── seed.py            # sample reviews through the real AI pipeline
│   ├── main.py                # compat entrypoint (`uvicorn main:app`)
│   ├── requirements.txt
│   ├── Procfile
│   └── .env.example
├── frontend/
│   ├── index.html             # links to both dashboards
│   ├── shared/config.js       # API_BASE: same origin locally, Render when deployed
│   ├── user/                  # user dashboard
│   └── admin/                 # admin dashboard
├── docs/
│   └── prompt-iterations.md   # earlier prompts and why they were replaced
├── netlify.toml
└── README.md
```

---

## ⚙️ Running the Project Locally

Locally the backend also serves both dashboards, so one process runs the whole app.

### 1. Install
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure
```bash
cp .env.example .env
```
Fill in `DATABASE_URL` (local PostgreSQL) and `GROQ_API_KEY`. Keep `SERVE_FRONTEND=true`.

### 3. (Optional) Seed sample data
```bash
python -m scripts.seed --reset
```
`--reset` empties the `reviews` table first and refuses to run against a non-local database.

### 4. Run
```bash
uvicorn app.main:app --reload
```

- User dashboard: http://localhost:8000/user/user_dashboard.html
- Admin dashboard: http://localhost:8000/admin/admin_dashboard.html
- API docs: http://localhost:8000/docs

### 🔄 End-to-End Flow (Local)

- Open User Dashboard
- Submit rating + review
- AI-generated response appears
- Open Admin Dashboard
- Submitted review appears with AI summary & actions
- Refresh pages → data persists

---

## 🔐 Environment Variables

| Variable | Required | Purpose |
|---|---|---|
| `DATABASE_URL` | yes | PostgreSQL connection string |
| `GROQ_API_KEY` | yes | Groq API key |
| `GROQ_MODEL` | no | Groq model id, default `openai/gpt-oss-20b` |
| `SERVE_FRONTEND` | no | `true` to serve dashboards from the API (local dev) |
