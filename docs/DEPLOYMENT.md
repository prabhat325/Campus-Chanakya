# Deployment Guide — Campus Chanakya

Campus Chanakya is pre-configured for **Render** (FastAPI backend) + **Vercel** (React frontend), or single-host **Docker Compose**.

---

## 1. Deploy Backend on Render (Free Tier)
1. Push your repository to GitHub (`prabhat325/Campus-Chanakya`).
2. In Render, click **New + → Blueprint** and select `prabhat325/Campus-Chanakya`.
3. Render automatically reads `render.yaml`:
   - **Build:** `pip install -r backend/requirements-prod.txt`
   - **Start:** `uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT`
   - **Env Vars:** `SECRET_KEY` (auto-generated), `AUTO_SEED_DEMO=true` (seeds 50 students, 50 teachers, 6-dept timetables, 21 clubs, 13 notices on startup).
4. Optional: add `GEMINI_API_KEY` in Render Environment if you want live Gemini responses (otherwise deterministic fallbacks are used automatically).
5. Copy your deployed backend URL (e.g., `https://campus-chanakya-api.onrender.com`).

---

## 2. Deploy Frontend on Vercel
1. In Vercel, click **Add New → Project** and import `prabhat325/Campus-Chanakya`.
2. Set **Root Directory** to `frontend`.
3. Add Environment Variable:
   - `VITE_API_BASE_URL` = `https://campus-chanakya-api.onrender.com/api`
4. Deploy! `frontend/vercel.json` handles React Router SPA rewrites automatically.
5. Once live, update `CORS_ORIGINS` on Render to your Vercel URL (e.g., `https://campus-chanakya.vercel.app`).

---

## 3. Deploy with Docker Compose (Any VPS)
```bash
cp .env.example .env  # set SECRET_KEY
docker compose up --build -d
```
