# NeuReSearch

Pretraga neuroloških istraživanja: **Svako neurološko istraživanje, na jednom mjestu**.

Za izabranu bolest aplikacija prikazuje nove terapije, studije u koje se korisnik može uključiti i najnovija istraživanja, na crnogorskom jeziku. Detaljna specifikacija je u [CLAUDE.md](CLAUDE.md), a stanje rada u [PROGRESS.md](PROGRESS.md).

```
GitHub Actions (1x dnevno) -> javni API-ji -> Neon baza <- Render (FastAPI) <- Vercel (React)
```

## Lokalno pokretanje

```
# backend
cd backend
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python -m app.seed_demo              # demo podaci iz samples/
uvicorn app.main:app --reload        # http://localhost:8000/docs
pytest

# frontend
cd frontend
npm install
npm run dev                          # http://localhost:5173
npm run build
```

Aplikacija je informativna i ne daje medicinske savjete.
