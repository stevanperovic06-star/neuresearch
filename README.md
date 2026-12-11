# NeuReSearch

**NeuReSearch – pretraga neuroloških istraživanja.** Svako neurološko istraživanje, na jednom mjestu.

Korisnik (pacijent, član porodice, ljekar ili student) kroz filtere unese bolest, starost, pol, područje i šta ga zanima. **Ekspertni sistem** iz prikupljenih podataka izdvaja relevantno i uz svaki rezultat objašnjava zašto ga prikazuje: nove terapije odobrene u EU, terapije u kasnoj fazi ispitivanja (uključujući lijekove dostupne prije odobrenja), studije za koje korisnik možda ispunjava osnovne uslove i najnovija istraživanja. Sav sadržaj je na crnogorskom jeziku. Aplikacija je informativna i ne daje medicinske savjete.

Studentski projekat za predmet *Savremene tehnologije* (UDG, FIST), oblast neurologija.

- Aplikacija: https://neuresearch-lgps.vercel.app
- API dokumentacija: https://neuresearch-api.vercel.app/docs
- Specifikacija: [CLAUDE.md](CLAUDE.md), stanje rada: [PROGRESS.md](PROGRESS.md)

## Arhitektura

```
ClinicalTrials.gov ─┐
PubMed E-utilities ─┤                                         ┌─> Ekspertni sistem ─┐
EMA JSON podaci ────┼─> Sakupljač (GitHub Actions, 1x dnevno) ─> Prevod ─> Neon baza ──┴─> REST API (Vercel) ─> React (Vercel)
Wikimedia Pageviews ┘
```

- Frontend i API **nikad** ne zovu spoljne API-je pri zahtjevu korisnika; sakupljač upisuje u bazu, aplikacija čita iz baze.
- **Ekspertni sistem** (sopstveni kod u Pythonu): baza znanja (`knowledge/`), baza činjenica (`expert/facts.py`), mehanizam zaključivanja – ulančavanje unaprijed (`expert/engine.py`) i objašnjenje „Zašto vidim ovo?" (`expert/recommend.py`). Pravila su opisana na stranici „Kako radi" i na `/api/rules`.
- **Privatnost:** filteri se ne čuvaju i ne loguju. Jedino se bilježi anonimni dnevni broj pretraga po bolesti i anonimne ocjene korisnosti.
- Prevod: rječnik za strukturirana polja, mašinski prevod (bosanski + rječnik crnogorskih pojmova) za slobodan tekst, sa kešom i mjesečnim limitom.

## Izvori podataka

Samo javni API-ji i zvanični otvoreni podaci (bez scrapinga, blogova, foruma i društvenih mreža):
ClinicalTrials.gov API v2, PubMed E-utilities, EMA JSON podaci, Wikimedia Pageviews API.

## Lokalno pokretanje

```
# backend
cd backend
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python -m app.seed_demo              # demo podaci iz samples/ (ili: python -m app.collector.run dravet)
uvicorn app.main:app --reload        # http://localhost:8000/docs
pytest

# frontend
cd frontend
npm install
copy .env.example .env               # VITE_API_URL=http://localhost:8000
npm run dev                          # http://localhost:5173
npm run build
```

## Objava (besplatno)

Frontend i API su dva Vercel projekta (Root Directory `frontend` i `backend`), baza je Neon (PostgreSQL), a dnevno prikupljanje radi GitHub Actions (`.github/workflows/collect.yml`, Secrets: `DATABASE_URL`, `NCBI_EMAIL`, `NCBI_API_KEY`, `TRANSLATION_PROVIDER`, ključ za prevod). Ključevi se nikad ne stavljaju u kod ni na GitHub.

## Tim

Studenti UDG FIST (imena članova tima dodati prije predaje).
