# FinGuard AI — Deployment Guide

## Option 1: Docker Compose (PostgreSQL + FastAPI + Nginx React)
1. Copy `.env.example` to `.env` and set a strong `SECRET_KEY` (and optional `GEMINI_API_KEY` / `OPENAI_API_KEY` / `TAVILY_API_KEY`).
2. Start all services:
```bash
docker compose up --build -d
```
3. Access:
   - Frontend: `http://localhost:5173`
   - Backend API & Docs: `http://localhost:8000/docs`

## Option 2: Production Split Deployment
- **Backend**: Deploy `backend/` on Render, Railway, Fly.io, or Cloud Run with `uvicorn app.main:app --host 0.0.0.0 --port $PORT`, pointing `DATABASE_URL` to managed PostgreSQL (e.g., Supabase Postgres / RDS) and setting `CORS_ORIGINS` to your production frontend origin.
- **Frontend**: Run `npm run build` in `frontend/` and deploy `frontend/dist/` to Vercel, Netlify, or Cloudflare Pages with `VITE_API_BASE_URL` pointing to the deployed backend `/api` URL.

## Security Checklist Before Production
- Replace `SECRET_KEY` in `.env` with >= 32 random bytes.
- Set `APP_ENV=production`.
- Restrict `CORS_ORIGINS` strictly to trusted frontend domains.
- Never place `GEMINI_API_KEY`, `OPENAI_API_KEY`, or `TAVILY_API_KEY` in `frontend/.env`.
