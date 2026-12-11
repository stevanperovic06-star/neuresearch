# PROGRESS

## Faza 1 – kostur i objava (u toku)
Urađeno:
- Backend: `psycopg`, pretvaranje `postgres://` prefiksa, `pool_pre_ping`, CORS regex za Vercel, `GET /`, `GET /api/health` (bez baze), scheduler samo uz `ENABLE_SCHEDULER=true`, `/api/admin/collect` vraća 202, `seed_demo.py`, testovi (3).
- Backend ide na Vercel (projekat `neuresearch-api`, Root Directory `backend`, `backend/api/index.py` + `backend/vercel.json`) umjesto Rendera, po odluci korisnika; `render.yaml` obrisan. Workflow: `.github/workflows/collect.yml`.
- Frontend prebačen na React + Vite (stari HTML obrisan): `vercel.json`, `api.js` (VITE_API_URL, 3 pokušaja, timeout 70 s), `ServerWaking`, tokeni.
- Obrisan ARHITEKTURA.md i stari HTML frontend.

Slijedi: koraci koje radi čovjek (Neon, Render, Vercel, UptimeRobot, GitHub Secrets), prvo punjenje baze, pa faza 2.

Otvorena pitanja:
- `DATABASE_URL` u `backend/.env` je još SQLite (nije Neon).
- `gh` nije instaliran, GitHub Secrets se dodaju ručno.
- Stari sakupljač (`collector/run.py`) se prepisuje u fazi 3.
