# NeuReSearch

## O projektu

**NeuReSearch – pretraga neuroloških istraživanja.** Ime se piše tačno ovako: `NeuReSearch` (veliko N, R i S). „Neu“ dolazi od neuro, „ReSearch“ od research (istraživanje), a veliko S izdvaja riječ „search“ (pretraga). Slogan na početnoj stranici: „Svako neurološko istraživanje, na jednom mjestu“. U logotipu istakni slova „Re“ i „Search“ drugom bojom ili debljinom, da se ime ne čita kao „neural search“.

**Svrha:** korisnik (pacijent, član porodice, ljekar ili student) kroz filtere unese za koju neurološku bolest traži informacije, svoju starost, pol, područje i šta ga zanima. **Ekspertni sistem** zatim iz prikupljenih podataka izdvoji ono što je za njega relevantno i za svaki rezultat objasni zašto ga prikazuje:

1. nove terapije odobrene u Evropskoj uniji,
2. terapije u kasnoj fazi kliničkog ispitivanja, uključujući lijekove dostupne prije odobrenja,
3. kliničke studije za koje korisnik možda ispunjava osnovne uslove (starost, pol, lokacija),
4. najnovija istraživanja, smjernice i primjeri iz prakse.

Fokus je na **terapijama** (lijekovi, biološke i genske terapije, stimulacija, procedure, rehabilitacija, digitalne terapije, ishrana). Procedure i zahvati se prikazuju, ali u svojoj kategoriji i uz napomenu da o njima odlučuje ljekar.

Ovo je studentski projekat za predmet *Savremene tehnologije* (UDG, FIST), oblast **neurologija**. Podaci se prikupljaju **isključivo preko javnih API-ja i zvaničnih otvorenih podataka**, bez web scrapinga HTML stranica i **bez neprovjerenih izvora** (blogovi, forumi, društvene mreže). Sav sadržaj se korisniku prikazuje **na crnogorskom jeziku**.

Aplikacija je informativna i ne daje medicinske savjete. Nikad ne piši „ova studija je za vas“ ili „trebalo bi da uzimate“, nego „možda ispunjavate osnovne uslove; o učešću odlučujete sa svojim ljekarom i timom studije“.

Rok za kompletnu implementaciju: **11.12.2026.** (večeras). Kod ide na javni GitHub repozitorijum `https://github.com/stevanperovic06-star/neuresearch`, aplikacija na javni link.

## Tehnologije

| Sloj | Tehnologija |
| --- | --- |
| Backend, sakupljač, ekspertni sistem | Python 3.11+, FastAPI, SQLAlchemy 2, Pydantic, `requests`, APScheduler (samo lokalno) |
| Baza | SQLite lokalno, PostgreSQL (Neon) u produkciji preko `DATABASE_URL`; drajver `psycopg[binary]` |
| Frontend | JavaScript, React + Vite, React Router, Chart.js (`react-chartjs-2`), Leaflet (`react-leaflet`), `motion` (animacije), `lucide-react` (ikonice), Three.js preko `@react-three/fiber`, `@react-three/drei`, `@react-three/postprocessing` |
| Mašinski prevod | Google Cloud Translation ili DeepL (podesivo) |
| Testovi | pytest (backend), sa snimljenim primjerima odgovora API-ja |
| Hosting (sve besplatno) | Frontend: Vercel (Hobby). Backend: Render (Free web service). Baza: Neon (Free). Prikupljanje: GitHub Actions. Održavanje budnim: UptimeRobot (Free) |

Ekspertni sistem piši **sopstvenim, jednostavnim kodom u Pythonu** (bez biblioteke `experta`), da ga studenti mogu objasniti na odbrani. Ne dodaji druge velike biblioteke bez potrebe. Dozvoljene frontend biblioteke su samo gore navedene; **ne koristi Motion+** (plaćeno), GSAP, Tailwind ni UI kit, osim ako ih projekat već koristi. Verzije: **React 19 → `@react-three/fiber@9`**, React 18 → `@react-three/fiber@8` (i odgovarajuće `drei` i `postprocessing`); provjeri u `package.json`. `motion` se uvozi kao `import { motion } from "motion/react"`.

## Arhitektura

```
ClinicalTrials.gov ─┐
PubMed E-utilities ─┤                                                ┌─> Ekspertni sistem ─┐
EMA JSON podaci ────┼─> Sakupljač (GitHub Actions, 1x dnevno) ─> Prevod ─> Neon baza         ├─> REST API (Render) ─> React (Vercel)
Wikimedia Pageviews ┤                                                └──────────────────────┘        ▲
(+ opciono izvori) ─┘                                                                       Filteri korisnika
```

**Važna pravila:**
- Frontend i REST API **nikad** ne zovu spoljne API-je pri zahtjevu korisnika. Sakupljač upisuje podatke u bazu, a aplikacija čita iz baze.
- Sakupljač **ne radi na Render-u** (512 MB RAM-a, restart u bilo kom trenutku, nema trajnog diska). Radi u GitHub Actions i piše direktno u Neon.
- Mašinski prevod se radi **u sakupljaču**, jednom po tekstu, i čuva se u bazi.
- Filteri korisnika (bolest, starost, pol, uloga, oblik bolesti) **ne čuvaju se i ne loguju**. Ekspertni sistem ih obradi u memoriji i vrati rezultat. Jedini izuzeci su anonimni dnevni brojač pretraga po bolesti i anonimne ocjene korisnosti (vidi „Interesovanje javnosti i ocjene“).

## Struktura repozitorijuma

```
neuresearch/
├── CLAUDE.md                      # ovaj fajl (jedini fajl sa uputstvima)
├── PROGRESS.md                    # stanje rada: šta je urađeno, šta slijedi, otvorena pitanja
├── README.md
├── render.yaml                    # Render Blueprint
├── .github/workflows/collect.yml  # dnevno prikupljanje podataka
├── backend/
│   ├── requirements.txt
│   ├── .env.example
│   ├── app/
│   │   ├── main.py                # FastAPI, CORS, ruteri
│   │   ├── config.py
│   │   ├── db.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── seed_demo.py           # puni bazu iz samples/
│   │   ├── knowledge/
│   │   │   ├── diseases.py        # bolesti, klasifikacija, sinonimi, upiti, oblici bolesti
│   │   │   ├── treatment_categories.py  # kategorije liječenja
│   │   │   ├── glossary.py
│   │   │   └── rules.py
│   │   ├── expert/
│   │   │   ├── facts.py
│   │   │   ├── engine.py
│   │   │   └── recommend.py
│   │   ├── translation/translator.py
│   │   ├── collector/
│   │   │   ├── http.py
│   │   │   ├── clinicaltrials.py  # studije + Expanded Access
│   │   │   ├── pubmed.py          # radovi, smjernice, prikazi slučajeva
│   │   │   ├── ema.py
│   │   │   ├── wikipedia.py       # pregledi članaka (interesovanje javnosti)
│   │   │   ├── europepmc.py       # opciono
│   │   │   ├── text_analysis.py
│   │   │   └── run.py
│   │   ├── routers/
│   │   └── scheduler.py
│   ├── samples/
│   └── tests/
└── frontend/
    ├── package.json
    ├── vercel.json
    ├── .env.example
    └── src/
        ├── api.js
        ├── styles/tokens.css
        ├── pages/
        ├── components/
        │   └── anim/              # NeuroTitle, RevealWords, CountUp, MagneticButton
        └── three/                 # NeuralHero.jsx, Neuron3D.jsx
```

Konvencija: **kod, nazivi fajlova, tabela i polja su na engleskom; sav tekst koji korisnik vidi je na crnogorskom jeziku (latinica, ijekavica).**

## Baza znanja: bolesti

Bolesti se definišu u `backend/app/knowledge/diseases.py`. Svaka bolest ima: `slug`, naziv na crnogorskom, kategoriju, klasu učestalosti (**samo interno**), sinonime na engleskom, upit za ClinicalTrials.gov, upit za PubMed, ključne riječi za prepoznavanje u EMA podacima, `wiki_title` (naslov članka na engleskoj Wikipediji) i, gdje ima smisla, `subtypes` (oblici bolesti). Nova bolest se dodaje samo ovdje.

**Klasifikacija učestalosti** (definicija EU): bolest je **rijetka** ako pogađa manje od 1 na 2.000 osoba. Multipla skleroza po toj definiciji **nije** rijetka. **Korisniku se oznaka „rijetka“ ni „česta“ nigdje ne prikazuje**; klasifikacija služi samo pravilima K1–K4 i stranici „Kako radi“.

### Početna lista

| slug | Naziv (UI) | Kategorija | Učestalost (interno) | ClinicalTrials `query.cond` | PubMed upit |
| --- | --- | --- | --- | --- | --- |
| alzheimer | Alchajmerova bolest | Neurodegenerativne bolesti | česta | Alzheimer Disease | "Alzheimer Disease"[MeSH] |
| parkinson | Parkinsonova bolest | Neurodegenerativne bolesti | česta | Parkinson Disease | "Parkinson Disease"[MeSH] |
| als | Amiotrofična lateralna skleroza (ALS) | Neurodegenerativne bolesti | rijetka | Amyotrophic Lateral Sclerosis | "Amyotrophic Lateral Sclerosis"[MeSH] |
| huntington | Hantingtonova bolest | Neurodegenerativne bolesti | rijetka | Huntington Disease | "Huntington Disease"[MeSH] |
| multiple-sclerosis | Multipla skleroza | Autoimune i demijelinizacione bolesti | česta | Multiple Sclerosis | "Multiple Sclerosis"[MeSH] |
| nmosd | Neuromijelitis optika (NMOSD) | Autoimune i demijelinizacione bolesti | rijetka | Neuromyelitis Optica | "Neuromyelitis Optica"[MeSH] |
| myasthenia-gravis | Mijastenija gravis | Neuromišićne bolesti | rijetka | Myasthenia Gravis | "Myasthenia Gravis"[MeSH] |
| sma | Spinalna mišićna atrofija (SMA) | Neuromišićne bolesti | rijetka | Spinal Muscular Atrophy | "Muscular Atrophy, Spinal"[MeSH] |
| duchenne | Dišenova mišićna distrofija | Neuromišićne bolesti | rijetka | Duchenne Muscular Dystrophy | "Muscular Dystrophy, Duchenne"[MeSH] |
| epilepsy | Epilepsija | Epilepsije | česta | Epilepsy | "Epilepsy"[MeSH] |
| dravet | Dravetov sindrom | Epilepsije | rijetka | Dravet Syndrome | "Dravet syndrome"[tiab] |
| stroke | Moždani udar | Cerebrovaskularne bolesti | česta | Stroke | "Stroke"[MeSH] |
| migraine | Migrena | Glavobolje | česta | Migraine Disorders | "Migraine Disorders"[MeSH] |
| friedreich | Fridrajhova ataksija | Nasljedne ataksije | rijetka | Friedreich Ataxia | "Friedreich Ataxia"[MeSH] |

### Prvi talas proširenja (vjerovatno prolaze uslov)

| slug | Naziv (UI) | Kategorija | Učestalost (interno) | ClinicalTrials `query.cond` | PubMed upit |
| --- | --- | --- | --- | --- | --- |
| lennox-gastaut | Lenoks-Gastoov sindrom | Epilepsije | rijetka | Lennox Gastaut Syndrome | "Lennox Gastaut Syndrome"[MeSH] |
| tuberous-sclerosis | Tuberozna skleroza | Neurokutani sindromi | rijetka | Tuberous Sclerosis | "Tuberous Sclerosis"[MeSH] |
| nf1 | Neurofibromatoza tip 1 | Neurokutani sindromi | rijetka | Neurofibromatosis 1 | "Neurofibromatosis 1"[MeSH] |
| hattr | Nasljedna transtiretinska amiloidoza sa polineuropatijom | Periferne neuropatije | rijetka | Familial Amyloid Polyneuropathy | "Amyloid Neuropathies, Familial"[MeSH] |
| cidp | Hronična inflamatorna demijelinizaciona poliradikuloneuropatija (CIDP) | Periferne neuropatije | rijetka | Chronic Inflammatory Demyelinating Polyradiculoneuropathy | "Polyradiculoneuropathy, Chronic Inflammatory Demyelinating"[MeSH] |
| msa | Multipla sistemska atrofija | Neurodegenerativne bolesti | rijetka | Multiple System Atrophy | "Multiple System Atrophy"[MeSH] |
| psp | Progresivna supranuklearna paraliza | Neurodegenerativne bolesti | rijetka | Progressive Supranuclear Palsy | "Supranuclear Palsy, Progressive"[MeSH] |
| ftd | Frontotemporalna demencija | Neurodegenerativne bolesti | rijetka | Frontotemporal Dementia | "Frontotemporal Dementia"[MeSH] |
| narcolepsy | Narkolepsija | Poremećaji spavanja | rijetka | Narcolepsy | "Narcolepsy"[MeSH] |
| dm1 | Miotonička distrofija tip 1 | Neuromišićne bolesti | rijetka | Myotonic Dystrophy | "Myotonic Dystrophy"[MeSH] |

### Drugi talas (dodaj samo ako prođu provjeru)

| slug | Naziv (UI) | Kategorija | ClinicalTrials `query.cond` | PubMed upit |
| --- | --- | --- | --- | --- |
| fshd | Facioskapulohumeralna mišićna distrofija | Neuromišićne bolesti | Facioscapulohumeral Muscular Dystrophy | "Muscular Dystrophy, Facioscapulohumeral"[MeSH] |
| sca | Spinocerebelarne ataksije | Nasljedne ataksije | Spinocerebellar Ataxias | "Spinocerebellar Ataxias"[MeSH] |
| cmt | Šarko-Mari-Tutova bolest | Periferne neuropatije | Charcot-Marie-Tooth Disease | "Charcot-Marie-Tooth Disease"[MeSH] |
| mogad | Bolest povezana sa MOG antitijelima (MOGAD) | Autoimune i demijelinizacione bolesti | MOG Antibody Disease | ("MOGAD"[tiab] OR "MOG antibody"[tiab]) |
| angelman | Anđelmanov sindrom | Genetski neurorazvojni sindromi | Angelman Syndrome | "Angelman Syndrome"[MeSH] |
| rett | Retov sindrom | Genetski neurorazvojni sindromi | Rett Syndrome | "Rett Syndrome"[MeSH] |
| mld | Metahromatska leukodistrofija | Leukodistrofije | Metachromatic Leukodystrophy | "Leukodystrophy, Metachromatic"[MeSH] |
| cln2 | Batenova bolest (CLN2) | Leukodistrofije | CLN2 | "Neuronal Ceroid-Lipofuscinoses"[MeSH] AND CLN2[tiab] |

**Kriterijum:** rijetka bolest ostaje na listi samo ako na ClinicalTrials.gov ima **najmanje 10 aktivnih studija** (`RECRUITING` ili `NOT_YET_RECRUITING`). U fazi 2 provjeri pomoću `countTotal=true` za svaku bolest (i staru i novu) i upiši tabelu brojeva u `PROGRESS.md`. Bolesti sa premalo podataka izbaci. Provjeri i da svaki PubMed upit vraća rezultate (posebno `[tiab]` upite).

**Oblici bolesti** (`subtypes`, za filter „Oblik bolesti“; ključne riječi se porede sa naslovom i uslovima studije):

| Bolest | Oblici (UI) | Ključne riječi (engleski) |
| --- | --- | --- |
| Multipla skleroza | relapsno-remitentna, sekundarno progresivna, primarno progresivna | relapsing; secondary progressive; primary progressive |
| Alchajmerova bolest | blago kognitivno oštećenje / rana faza, umjerena i teška faza | mild cognitive impairment, prodromal, early; moderate, severe |
| Epilepsija | žarišna, generalizovana, otporna na lijekove | focal; generalized; drug-resistant, refractory |
| Moždani udar | akutna faza, oporavak i rehabilitacija | acute; rehabilitation, chronic, recovery |
| Migrena | epizodna, hronična | episodic; chronic |
| SMA | tip 1, tip 2, tip 3 | type 1; type 2; type 3 |

Države regiona za područje „Region“: Montenegro, Serbia, Croatia, Bosnia and Herzegovina, Slovenia, North Macedonia, Albania, Kosovo.

## Kategorije liječenja

Novi fajl `knowledge/treatment_categories.py`. Svaka intervencija dobija jednu ili više kategorija prema **ključnim riječima** u nazivu i opisu (mala slova, poređenje po cijeloj riječi ili frazi) i prema **tipu iz ClinicalTrials.gov** (`armsInterventionsModule.interventions[].type`). Ključne riječi se provjeravaju prije tipa, jer tip često nije precizan.

| slug | Kategorija (UI) | Objašnjenje ispod (UI) | Tip iz API-ja | Ključne riječi (engleski) |
| --- | --- | --- | --- | --- |
| drugs | Lijekovi | Tablete, injekcije i infuzije | `DRUG`, `COMBINATION_PRODUCT` | — |
| biologics | Ciljani biološki lijekovi | Antitijela koja djeluju direktno na uzrok bolesti ili na imuni sistem | `BIOLOGICAL` | antibody, -mab (naziv završava na „mab“), immunoglobulin, IVIG |
| gene-cell | Genske i ćelijske terapije | Liječenje koje ispravlja ili „utišava“ gen, ili koristi ćelije | `GENETIC` | gene therapy, AAV, antisense, oligonucleotide, siRNA, RNAi, gene editing, CRISPR, cell therapy, stem cell |
| neuromodulation | Stimulacija mozga i nerava | Uređaji koji impulsima ili ultrazvukom utiču na rad nervnog sistema | `DEVICE` | stimulation, neuromodulation, DBS, TMS, tDCS, vagus nerve, focused ultrasound |
| procedures | Procedure i zahvati | Postupci u bolnici, npr. ugradnja stimulatora ili uklanjanje krvnog ugruška | `PROCEDURE`, `RADIATION` | thrombectomy, plasma exchange, plasmapheresis, surgery, implantation |
| rehab | Rehabilitacija i vježbe | Fizikalna, govorna i kognitivna terapija | `BEHAVIORAL` | rehabilitation, physiotherapy, physical therapy, exercise, speech therapy, cognitive training |
| digital | Digitalne terapije | Aplikacije, video-igre i virtuelna stvarnost kao dio liječenja | (bilo koji) | app, smartphone, digital, virtual reality, VR, video game, software, telemedicine |
| nutrition | Ishrana i dodaci | Posebna ishrana i dodaci ishrani | `DIETARY_SUPPLEMENT` | diet, ketogenic, supplement, vitamin |

- Ako nijedno pravilo ne pogodi, a tip je `DEVICE`, kategorija je „Stimulacija mozga i nerava“. Tipovi `DIAGNOSTIC_TEST` i `OTHER` bez pogođene ključne riječi nemaju kategoriju liječenja i ne prikazuju se u odjeljcima o liječenju (ostaju u opštoj listi studija).
- Uz naziv kategorije u rezultatima stoji mala oznaka, npr. „Genska terapija“, „Stimulacija“.
- Procedure i zahvati se prikazuju **samo u svojoj kategoriji**, sa napomenom „Zahvat se izvodi u bolnici; o tome da li je pogodan za vas odlučuje ljekar.“ Nikad u kategoriji „Lijekovi“.
- Za lijekove iz EMA podataka kategorija se određuje istim ključnim riječima iz naziva i aktivne supstance (npr. supstanca na „-mab“ → „Ciljani biološki lijekovi“).
- Testovi: za svaku kategoriju bar jedan primjer koji upada i jedan koji ne upada.

## Izvori podataka

Prije pisanja parsera **napravi stvarne probne pozive, snimi odgovore u `backend/samples/` i pročitaj stvarnu strukturu**. Ne pretpostavljaj nazive polja; ako se razlikuju od navedenih, vjeruj stvarnom odgovoru i ažuriraj ovaj fajl. Ako izvor ne radi kako je opisano (traži ključ, nema API, drugačija polja), preskoči ga i zapiši razlog u `PROGRESS.md`.

### 1. ClinicalTrials.gov API v2 (obavezno)

- URL: `https://clinicaltrials.gov/api/v2/studies`, bez API ključa. Dokumentacija: https://clinicaltrials.gov/data-api/api
- Parametri: `query.cond`, `filter.overallStatus`, `pageSize`, `pageToken`, `countTotal=true`, `format=json`, opciono `fields`.
- Paginacija: `nextPageToken` se šalje kao `pageToken`, dok ga ima.
- Tri prolaza po bolesti:
  1. **Aktivne studije** (`RECRUITING,NOT_YET_RECRUITING`): puni zapisi.
  2. **Sve studije za statistiku**: samo lagana polja preko `fields`. Ako probni poziv potvrdi filter po datumu posljednje izmjene (`LastUpdatePostDate`), uzimaj samo izmijenjene.
  3. **Lijekovi dostupni prije odobrenja (Expanded Access)**: zapisi tipa `EXPANDED_ACCESS`. Na probnom pozivu provjeri tačan način filtriranja (`filter.advanced` sa `AREA[StudyType]` ili `query.term`) i vrijednosti statusa (npr. `AVAILABLE`). Čuvaju se u `studies`, sa `study_type` i `expanded_access_status`.
- Polja (u `protocolSection`, provjeri na uzorku):
  - `identificationModule.nctId`, `briefTitle`
  - `statusModule.overallStatus`, `startDateStruct.date`, `studyFirstPostDateStruct.date`
  - `designModule.phases`, `designModule.studyType`
  - `conditionsModule.conditions`
  - `armsInterventionsModule.interventions[]` → `type`, `name`
  - `descriptionModule.briefSummary`
  - `eligibilityModule.minimumAge`, `maximumAge`, `sex`, `healthyVolunteers`, `eligibilityCriteria`
  - `sponsorCollaboratorsModule.leadSponsor.name`
  - `contactsLocationsModule.locations[]` → `facility`, `city`, `country`, `geoPoint.lat`, `geoPoint.lon`
- Starost dolazi kao tekst (`"18 Years"`, `"6 Months"`); pretvori u godine (mjeseci / 12). Ako nedostaje, granica ne postoji.
- Link: `https://clinicaltrials.gov/study/{nctId}`. Pauza 0,5 s između stranica.

### 2. PubMed E-utilities (obavezno)

- URL: `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/`.
- Bez ključa **najviše 3 zahtjeva u sekundi**, sa besplatnim `NCBI_API_KEY` 10. Pauziraj najmanje 0,34 s (0,1 s sa ključem). Uz svaki zahtjev šalji `tool=neuresearch` i `email=<NCBI_EMAIL>`.
- Tok:
  1. `esearch.fcgi?db=pubmed&term=<upit>&sort=pub_date&retmax=50&retmode=json` → `esearchresult.idlist`
  2. `esummary.fcgi?db=pubmed&id=<id1,id2,...>&retmode=json` → naslov, časopis, datum, autori, DOI, `pubtype`
  3. `efetch.fcgi?db=pubmed&id=<id1,id2,...>&rettype=abstract&retmode=xml` → sažeci (`AbstractText`, spoji više njih)
- Ograničenje na posljednjih 12 mjeseci; provjeri sintaksu datuma. Inkrementalno: samo radovi uneseni od posljednjeg uspješnog prikupljanja minus 2 dana (`datetype=edat`, `mindate`, `maxdate`).
- Tri upita po bolesti:
  - osnovni upit,
  - smjernice i pregledi: `<upit> AND (Practice Guideline[pt] OR Guideline[pt] OR Meta-Analysis[pt] OR Systematic Review[pt])`,
  - **prikazi slučajeva (iskustva iz prakse)**: `<upit> AND "Case Reports"[pt]`, najviše 30 radova.
- Link: `https://pubmed.ncbi.nlm.nih.gov/{pmid}/`

### 3. EMA – Evropska agencija za lijekove (obavezno)

- Zvanični otvoreni JSON podaci, ažurirani **dva puta dnevno** (06:00 i 18:00 po amsterdamskom vremenu). Stranica sa linkovima: https://www.ema.europa.eu/en/about-us/about-website/download-website-data-json-data-format
- Sa te stranice pronađi tačne URL-ove fajlova i upiši ih u ovaj fajl.
- Koristimo:
  - **Lijekovi** (centralno odobreni u EU): naziv, aktivna supstanca, terapijska oblast (`therapeutic_area_mesh`), status (`medicine_status`), datum odluke Evropske komisije (`european_commission_decision_date`), oznaka lijeka siročeta, link.
  - **Lijekovi siročad** (orphan designations): lijekovi u razvoju za rijetke bolesti.
- Bolest se prepoznaje poređenjem terapijske oblasti i indikacije sa nazivom i sinonimima iz baze znanja.
- Inkrementalno: SHA-256 preuzetog fajla; ako je isti kao prošli put, preskoči obradu.
- Ovo nije scraping: preuzimaju se zvanični fajlovi koje EMA objavljuje za ovu namjenu.

### 4. Wikimedia Pageviews API (interesovanje javnosti)

- Besplatan zvanični API bez ključa:
  `https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{wiki_title}/daily/{YYYYMMDD}/{YYYYMMDD}`
- Sakupljač jednom dnevno, za svaku bolest: zbir pregleda posljednjih 30 dana i prethodnih 30 dana. Šalji `User-Agent` sa nazivom projekta i e-mailom.
- Opciono: pregledi iz `sr.wikipedia`, `hr.wikipedia` i `bs.wikipedia` za „Interesovanje u regionu“, ako članci postoje.

### 5. Dodatni izvori (opciono, ovim redom, tek kad osnova radi)

- **Europe PMC REST API** (`https://www.ebi.ac.uk/europepmc/webservices/rest/search`, bez ključa): preprinti sa `SRC:PPR` i upitom bolesti, posljednjih 6 mjeseci. Duplikate sa PubMed-om ukloni po DOI-ju.
- **EMA pozitivna mišljenja (CHMP) i lista PRIME**: provjeri da li su u istim JSON fajlovima koje već preuzimamo.
- **MedlinePlus web servis (NLM)**: kratak opis bolesti jednostavnim jezikom za stranicu bolesti, prevodi se mašinski (keš).
- **EU portal kliničkih ispitivanja (CTIS)**: samo ako probni poziv pokaže javni besplatni API bez ključa.
- **Orphanet ORPHAcode API** (`https://api.orphacode.org`): ORPHA šifre i sinonimi; provjeri da li traži ključ.
- **openFDA** (`https://api.fda.gov/drug/drugsfda.json`): lijekovi odobreni u SAD.

### Zajednička pravila za HTTP pozive (`collector/http.py`)

- Timeout 30 s; do 3 pokušaja sa pauzom 1 s, 2 s, 4 s za greške 429 i 5xx.
- Greška se loguje i upisuje u `collection_runs`; greška jednog izvora ili bolesti ne prekida ostale.
- Upsert po `nct_id`, `pmid`, `ema_id` (bez duplikata).

## Prevod na crnogorski

Sav sadržaj se prikazuje na crnogorskom, u dva sloja.

**1. Rječnik (`knowledge/glossary.py`), bez spoljnog servisa.** Sva strukturirana polja prevode se rječnikom: statusi studija, faze, kategorije liječenja, pol, nazivi država, nazivi bolesti, kategorije bolesti, vrste radova, terapijske oblasti. 100% tačno i radi bez interneta.

**2. Mašinski prevod (`translation/translator.py`) za slobodan tekst:** naslovi studija i radova, kratki opisi, sažeci, indikacije lijekova.
- Crnogorski ne podržava nijedan servis za prevod. Prevodi se na **bosanski (`bs`)**, a zatim se rječnikom zamijene ključni medicinski pojmovi.
- Provajder: `TRANSLATION_PROVIDER=google | deepl | none`. Google Cloud Translation ima 500.000 besplatnih karaktera mjesečno. DeepL podršku za bosanski provjeri probnim pozivom.
- **Keš:** ključ je SHA-256 originalnog teksta, prevod se čuva u tabeli `translations`. Prevode se samo tekstovi kojih nema u kešu.
- **Mjesečni limit:** `TRANSLATION_MONTHLY_CHAR_LIMIT` (podrazumijevano 450000).
- **Prioritet:** (1) naslovi aktivnih studija, (2) nove terapije iz EMA, (3) naslovi radova, (4) kratki opisi studija, (5) sažeci radova.
- Ako prevod nije dostupan, prikazuje se engleski original uz poruku „Prevod trenutno nije dostupan“.
- Uz svaki mašinski preveden tekst stoji oznaka „Mašinski prevod – moguće su manje greške“ i link „Prikaži original“.

## Ekspertni sistem (glavni dio aplikacije)

Četiri jasno odvojena dijela u kodu (tako se brani na odbrani):

1. **Baza znanja** (`knowledge/diseases.py`, `treatment_categories.py`, `rules.py`): klasifikacija bolesti, kategorije liječenja i pravila „ako … onda …“.
2. **Baza činjenica** (`expert/facts.py`): činjenice iz filtera korisnika i iz podataka o studiji, lijeku ili radu.
3. **Mehanizam zaključivanja** (`expert/engine.py`): **ulančavanje unaprijed**. Pravila se primjenjuju na činjenice dok se ne prestanu pojavljivati nove. Svako pravilo se primijeni najviše jednom po stavci.
4. **Objašnjenje** (`expert/recommend.py`): uz svaki rezultat lista pravila koja su se aktivirala, sa opisom na crnogorskom („Zašto vidim ovo?“).

Svako pravilo u `rules.py` ima: `id`, `opis` (na crnogorskom), uslov, zaključak (nova činjenica ili oznaka) i prioritet. Pravila testiraj pytest-om nad izmišljenim profilima i snimljenim uzorcima, za svako pravilo bar jedan slučaj kad se aktivira i jedan kad se ne aktivira.

### Pravila

**Klasifikacija**
- **K1** Ako je bolest u bazi znanja označena kao rijetka, onda važi činjenica `rijetka_bolest`.
- **K2** Ako važi `rijetka_bolest` i korisnik nije izabrao područje, onda je područje „cijeli svijet“. Opis za korisnika: „Za ovu bolest ima malo studija, pa tražimo u cijelom svijetu.“ (bez riječi „rijetka“).
- **K3** Ako važi `rijetka_bolest`, onda se uključuju i EMA lijekovi siročad za tu bolest.
- **K4** Ako korisnik nije izabrao područje i bolest nije rijetka, onda je područje „Evropa“.

**Studije u kojima korisnik može učestvovati**
- **P1** Ako studija prima učesnike i starost korisnika je između minimalne i maksimalne starosti studije, onda `starost_odgovara`.
- **P2** Ako studija prima sve polove ili pol studije odgovara polu korisnika, onda `pol_odgovara`.
- **P3** Ako studija ima bar jednu lokaciju u izabranom području (ili izabranoj državi), onda `lokacija_odgovara`.
- **P4** Ako važe `starost_odgovara`, `pol_odgovara` i `lokacija_odgovara`, onda je studija „moguća studija“, visoka relevantnost.
- **P5** Ako starost ili pol ne odgovaraju, studija se ne prikazuje u odjeljku „Studije u koje se možete uključiti“.
- **P6** Ako korisnik nije unio starost ili pol, taj uslov se ne provjerava, a uz rezultat stoji napomena „Unesite starost i pol za precizniji rezultat“.
- **P7** Ako studija prima samo zdrave dobrovoljce, ne prikazuje se pacijentu kao moguća studija.
- **P8** Ako je izabran oblik bolesti i naslov ili uslovi studije sadrže njegovu ključnu riječ, onda `oblik_odgovara` (veća relevantnost). Ako studija ne pominje nijedan oblik, prikazuje se sa srednjom relevantnošću (ne isključuje se).

**Terapije**
- **T1** Ako je lijek odobren u EU u posljednjih 12 mjeseci i terapijska oblast odgovara bolesti, onda je „novo odobreno liječenje“, visoka relevantnost.
- **T2** Ako je studija u fazi 3 ili 4 i ima bar jednu intervenciju sa kategorijom liječenja, onda je „liječenje koje se ispituje“, srednja relevantnost.
- **T3** Ako je intervencija tipa GENETIC, dodaje se oznaka „Genska terapija“.
- **T4** Ako važi `rijetka_bolest` i postoji EMA status lijeka siročeta za tu bolest, onda je „terapija u razvoju“, visoka relevantnost.
- **T5** Ako intervencije studije nemaju nijednu kategoriju liječenja (dijagnostika, ostalo), studija se ne prikazuje u odjeljcima o liječenju. **Procedure i zahvati se prikazuju** u svojoj kategoriji, uz napomenu da odlučuje ljekar.
- **T7** (opciono, ako EMA podaci to sadrže) Ako postoji pozitivno mišljenje CHMP-a za lijek u oblasti bolesti, onda „Uskoro moguće odobrenje u EU“, visoka relevantnost.
- **T8** Ako je korisnik izabrao kategorije liječenja, prikazuju se samo stavke iz tih kategorija.
- **T9** Ako je stavka u kategoriji „Genske i ćelijske terapije“ ili „Ciljani biološki lijekovi“ i odobrena je ili je u kasnoj fazi, dobija oznaku „Inovacija“.
- (T6 je zamijenjeno pravilom T8.)

**Dostupno prije odobrenja**
- **E1** Ako je studija tipa Expanded Access i dostupna je, prikazuje se u odjeljku „Liječenje koje se ispituje“, srednja relevantnost, oznaka **„Dostupno prije odobrenja“**. Korisniku se nigdje ne prikazuje izraz „Expanded Access“ ni „eksperimentalno“.
- **E2** Uz svaku takvu stavku stoji: „Ovaj lijek još nije odobren, ali se u posebnim slučajevima može dobiti i prije odobrenja. To odobravaju ljekar, proizvođač i nadležna agencija. Razgovarajte sa svojim ljekarom.“ Pravila P1–P3 važe i ovdje.

**Istraživanja**
- **I1** Smjernice, meta-analize i sistematski pregledi: visoka relevantnost.
- **I2** Randomizovane kontrolisane studije: srednja relevantnost.
- **I3** Ostali radovi: niska relevantnost, sortiraju se po datumu.
- **I4** Prikaz slučaja: odjeljak „Primjeri iz prakse“, niska relevantnost, oznaka „Opisuje jednog ili nekoliko pacijenata – nije opšti dokaz“.
- **I5** (opciono) Preprint: niska relevantnost, oznaka „Nije još recenzirano“.

**Prikaz**
- **U1** Ako je uloga pacijent ili član porodice, prikazuje se objašnjenje jednostavnim jezikom, a puni stručni kriterijumi su dostupni na klik.
- **U2** Ako je uloga ljekar ili student, odmah se prikazuju puni kriterijumi, faza i sponzor.
- **S1** Uvijek: uz rezultate stoji napomena da aplikacija ne daje medicinske savjete.

Ocjene korisnika **ne utiču** na relevantnost; to se navodi na stranici „Kako radi“.

### Filteri (pretraga u tri koraka)

Sav tekst jednostavan i razumljiv; **stručni izraz smije stajati samo sitno u zagradi, uz jednostavan naziv**. U formi piši „Za koju bolest tražite informacije?“, a ne „Od čega bolujete?“.

**Korak 1 – Ko ste i za koju bolest tražite**

| Filter | Vrijednosti | Obavezno |
| --- | --- | --- |
| Uloga | pacijent, član porodice, ljekar, student | da |
| Bolest | polje za pretragu sa prijedlozima, grupisano po kategorijama, **samo nazivi (bez oznake rijetka/česta)** | da |
| Oblik bolesti | samo za bolesti koje imaju `subtypes` | ne |

**Korak 2 – Podaci za uslove učešća**

| Filter | Vrijednosti | Obavezno |
| --- | --- | --- |
| Pol | muški, ženski | ne |
| Starost | broj 0–110 | ne |
| Područje | Crna Gora, region, Evropa, cijeli svijet | ne |
| Država | konkretna država (kad je izabran region ili Evropa) | ne |

**Korak 3 – Šta vas zanima i kakvo liječenje**

„Šta vas zanima?“ (bar jedno; ispod svake opcije jedna rečenica objašnjenja):

| Opcija (UI) | Objašnjenje (UI) | Šta je iza (interno) |
| --- | --- | --- |
| Novo odobreno liječenje | Lijekovi i terapije nedavno odobreni u Evropskoj uniji | EMA, T1, T4, T7 |
| Liječenje koje se ispituje | Nove terapije u kasnoj fazi ispitivanja | T2, E1 |
| Studije u koje se možete uključiti | Ispitivanja koja sada primaju učesnike | P1–P8 |
| Nova saznanja | Najnovija istraživanja i preporuke stručnjaka | I1–I3, I5 |
| Primjeri iz prakse | Kako je liječenje djelovalo kod pojedinih pacijenata | I4 |

„Kakvo liječenje?“: 8 kartica sa ikonicom i objašnjenjem iz tabele „Kategorije liječenja“ (Lijekovi, Ciljani biološki lijekovi, Genske i ćelijske terapije, Stimulacija mozga i nerava, Procedure i zahvati, Rehabilitacija i vježbe, Digitalne terapije, Ishrana i dodaci). Može više; podrazumijevano sve.

„Više opcija“ (sklopivo; za ljekare i studente otvoreno podrazumijevano):

| Filter (UI) | Vrijednosti (UI) |
| --- | --- |
| Koliko je ispitivanje odmaklo | rani počeci (faza 1), provjera djelovanja (faza 2), velika ispitivanja (faza 3), nakon odobrenja (faza 4) |
| Kada počinje | prima učesnike sada / uskoro počinje |
| Koliko je novo | posljednjih 30 dana, 3 mjeseca, godinu dana |
| Vrsta izvora (za saznanja) | preporuke stručnjaka (smjernice), pregledi više studija (meta-analize), uporedna ispitivanja (randomizovane studije), primjeri iz prakse, najnoviji radovi prije recenzije (preprinti) |

### Izlaz

`POST /api/recommendations` vraća:
- odjeljke prema izboru u koraku 3, sortirane po relevantnosti pa po datumu,
- za svaku stavku: prevedeni naslov, kategoriju liječenja i oznake, relevantnost (visoka/srednja/niska), listu aktiviranih pravila sa opisima, link na original, oznaku mašinskog prevoda.

Kartice „klasifikacija bolesti“ **nema**.

## Obrada teksta (`collector/text_analysis.py`)

Nad sažecima radova jedne bolesti (na engleskom, prije prevoda):
1. mala slova, uklanjanje interpunkcije i brojeva (`re.sub`),
2. tokenizacija po razmacima,
3. uklanjanje engleskih stop-riječi (sopstvena lista) i riječi kraćih od 3 slova,
4. uklanjanje riječi koje su u gotovo svakom medicinskom sažetku (npr. *patients, study, results, methods, conclusion, disease*) i naziva same bolesti,
5. `collections.Counter(...).most_common(30)` → `top_terms`; pojmovi se prevode rječnikom ili mašinskim prevodom (keširano).

Kod jednostavan i dobro komentarisan, jer prati gradivo sa vježbi.

## Model podataka

| Tabela | Polja |
| --- | --- |
| `diseases` | id, slug, name_me, category_me, prevalence_class, synonyms (JSON), ct_query, pubmed_query, ema_keywords (JSON), wiki_title, subtypes (JSON) |
| `studies` | nct_id (PK), title, summary, status, phases (JSON), study_type, expanded_access_status, start_date, first_posted, sponsor, min_age_years, max_age_years, sex, healthy_volunteers, eligibility, url, updated_at |
| `study_interventions` | id, nct_id, name, type, category (slug iz kategorija liječenja) |
| `study_diseases` | nct_id, disease_id |
| `study_locations` | id, nct_id, facility, city, country, lat, lon |
| `study_stats` | nct_id, disease_id, status, phases, start_year, countries |
| `medicines` | ema_id (PK), name, active_substance, therapeutic_area, indication, status, decision_date, is_orphan, category, url, updated_at |
| `medicine_diseases` | ema_id, disease_id |
| `orphan_designations` | id, name, active_substance, condition, decision_date, url |
| `articles` | pmid (PK), disease_id, title, journal, pub_date, authors, abstract, doi, publication_types (JSON), is_case_report, is_preprint, url, updated_at |
| `translations` | id, source_hash, target_lang, translated_text, provider, created_at |
| `translation_usage` | month, characters_used |
| `top_terms` | disease_id, term, count |
| `public_interest` | disease_id, period_end, views_30d, views_prev_30d |
| `search_counts` | disease_id, day, count |
| `feedback` | id, item_type, item_id, useful, created_at |
| `collection_runs` | id, source, disease_id, started_at, finished_at, records, status (running, success, warning, error), error |

Ne čuvaj lične podatke korisnika. Nema naloga.

## Interesovanje javnosti i ocjene

**Interesovanje javnosti.** Pošto je sajt nov i nema posjetilaca, koristi se javna statistika pregleda članaka na Wikipediji (izvor 4). Na početnoj: top 10 bolesti po pregledima, sa strelicom trenda (u %) i malim grafikonom; klik otvara pretragu sa tom bolešću. Ispod uvijek piše: „Prema broju pregleda članaka na Wikipediji (engleski jezik), posljednjih 30 dana. Pokazuje interesovanje javnosti, ne učestalost bolesti.“ Isto, za jednu bolest, na ekranu Bolest.

**Najčešće pretraživano na NeuReSearch.** Pri svakoj pretrazi povećava se brojač u `search_counts` (bolest i dan). **Ne bilježi se** starost, pol, uloga, oblik bolesti, IP adresa ni išta drugo. Odjeljak se prikazuje tek kad ima bar 30 pretraga u posljednjih 30 dana; do tada se ne prikazuje. **Nikad se ne izmišljaju brojevi.** „O projektu“ jednom rečenicom objašnjava šta se broji.

**Ocjena korisnosti.** Ispod svake stavke rezultata: „Da li vam je ova informacija bila korisna?“ sa dugmadima „Da“ / „Ne“ (ikonice palac gore/dolje iz `lucide-react`). Ocjenjuje se korisnost informacije, ne terapija ni studija (to piše u tooltipu). `POST /api/feedback` sa `item_type` (study, medicine, article), `item_id`, `useful`. Bez IP adrese i ličnih podataka. Jedan glas po stavci po pregledaču (`localStorage`, u `try/catch`). Zaštita od zloupotrebe: ograničenje 30 zahtjeva na sat po IP adresi u memoriji servera, bez upisa u bazu. Prikaz „82% korisnika smatra ovo korisnim (17 ocjena)“ tek kad stavka ima bar 5 ocjena.

## REST API (FastAPI)

Odgovori su JSON; liste imaju paginaciju `page` i `page_size` (podrazumijevano 20, najviše 100). Sav tekst za prikaz vraća se već preveden, uz original u posebnom polju.

| Metoda i putanja | Opis |
| --- | --- |
| `GET /` | `{"app": "NeuReSearch API", "docs": "/docs"}` |
| `GET /api/health` | `{"ok": true}`, **bez ijednog upita bazi** (za UptimeRobot) |
| `GET /api/status` | vrijeme i ishod posljednjeg prikupljanja po izvoru (čita bazu) |
| `GET /api/diseases` | bolesti grupisane po kategorijama, sa brojem aktivnih studija (bez oznake učestalosti) |
| `GET /api/diseases/{slug}` | detalj bolesti: brojevi, posljednje novosti, oblici bolesti, opis za pacijente |
| `POST /api/recommendations` | **ekspertni sistem**; ništa se ne čuva osim brojača pretraga po bolesti |
| `GET /api/studies?disease=&country=&phase=&status=&category=` | studije sa filterima |
| `GET /api/studies/{nct_id}` | detalj studije sa lokacijama |
| `GET /api/therapies?disease=` | nove odobrene terapije i terapije u kasnoj fazi |
| `GET /api/articles?disease=&type=` | radovi, sortirani po datumu |
| `GET /api/stats/{disease}` | `by_year`, `by_phase`, `by_country` (top 10), `by_category`, `top_terms` |
| `GET /api/public-interest` | top bolesti po interesovanju, sa trendom |
| `GET /api/search-trends` | najčešće pretraživane bolesti (prazno dok nema 30 pretraga) |
| `POST /api/feedback` | anonimna ocjena korisnosti |
| `GET /api/rules` | sva pravila sa opisima na crnogorskom |
| `POST /api/admin/collect` | ručni test prikupljanja; zaglavlje `X-Admin-Token` = `ADMIN_TOKEN`; odmah vraća `202`, posao radi u pozadini |

FastAPI dokumentaciju na `/docs` zadrži.

## Ekrani

Sav tekst na crnogorskom. Interfejs radi na telefonu, sa krupnim fontom i dobrim kontrastom (korisnici su i starije osobe). Aplikacija ima **8 ekrana** (pretraga ima 3 koraka unutar jednog ekrana), podnožje na svakoj stranici i pomoćni ekran „Budimo server“.

| # | Ekran | Putanja |
| --- | --- | --- |
| 1 | Početna | `/` |
| 2 | Pretraga (3 koraka) | `/pretraga` |
| 3 | Rezultati | `/rezultati` |
| 4 | Detalj studije | `/studija/:nctId` |
| 5 | Bolesti (katalog) | `/bolesti` |
| 6 | Bolest (dashboard) | `/bolest/:slug` |
| 7 | Kako radi | `/kako-radi` |
| 8 | O projektu | `/o-projektu` |

1. **Početna**: naslov sa animiranim slovima (3D mreža neurona u pozadini), slogan, dugme „Pronađi informacije“, odjeljak „Interesovanje javnosti“, kratko „Kako radi“ u tri koraka, izvori podataka.
2. **Pretraga**: tri koraka sa trakom napretka (1/3, 2/3, 3/3), dugmad „Nazad“ i „Dalje“, sažetak izabranog prije slanja. Koraci i filteri kao u odjeljku „Filteri“.
3. **Rezultati**: odjeljci prema izboru, svaki sa brojem stavki. Svaka stavka: preveden naslov, oznake, relevantnost, dugme „Zašto vidim ovo?“ (lista aktiviranih pravila), oznaka mašinskog prevoda, link na original, ocjena korisnosti. **Bez mape i bez kartice klasifikacije bolesti.**
4. **Detalj studije**: opis, uslovi učešća, terapije, sponzor, mala mapa lokacija na dnu, dugme „Otvori na ClinicalTrials.gov“.
5. **Bolesti**: katalog po kategorijama, samo nazivi.
6. **Bolest**: opis za pacijente (MedlinePlus, ako je urađen), dashboard (studije po godini početka, po fazama, po kategoriji liječenja, top 10 država, najčešći pojmovi) i interesovanje javnosti za tu bolest.
7. **Kako radi**: skrol priča sa 3D neuronom u 4 koraka (činjenice → dendriti, pravila → soma, zaključivanje → akson, objašnjenje → sinapsa) i lista svih pravila iz `/api/rules`. Objašnjava i klasifikaciju bolesti, kategorije liječenja i da ocjene ne utiču na relevantnost. Služi i za odbranu.
8. **O projektu**: izvori podataka (svi koji se koriste), učestalost ažuriranja, način prevoda, šta se broji kod pretraga i ocjena, tim, napomena o odgovornosti.

Rječnik pojmova kao kratka objašnjenja uz filtere i oznake: faze, „prima učesnike“, randomizovana studija, lijek siroče, biološka terapija, genska terapija, „dostupno prije odobrenja“.

**Obavezno u podnožju svake stranice:**
- „Podaci: ClinicalTrials.gov, PubMed i Evropska agencija za lijekove. Posljednje ažuriranje: <datum posljednjeg uspješnog prikupljanja iz `/api/status`>.“
- „NeuReSearch je informativni alat i ne daje medicinske savjete. O liječenju i učešću u kliničkoj studiji odlučite zajedno sa svojim ljekarom.“
- Ako je posljednje uspješno ažuriranje starije od 3 dana: „Podaci možda nisu najnoviji.“

Svaki ekran obrađuje stanja: učitavanje, prazan rezultat („Za izabrane filtere trenutno nema rezultata“) i grešku servera. **Buđenje servera**: ako prvi zahtjev traje duže od 3 s, prikaži „Budimo server… Prvo učitavanje može trajati do jednog minuta.“ sa malim 3D neuronom; zahtjev se ponavlja do 3 puta sa pauzom 5 s; ukupni timeout 70 s.

## Dizajn

### Vizuelni pravac: „bioluminiscentni neuroni“

Tokeni u `src/styles/tokens.css`:

| Token | Vrijednost | Namjena |
| --- | --- | --- |
| `--bg` | `#060912` | pozadina |
| `--surface` | `rgba(18, 26, 46, 0.6)` | kartice |
| `--border` | `rgba(255, 255, 255, 0.08)` | tanke ivice |
| `--text` | `#EAF0FA` | glavni tekst |
| `--text-muted` | `#A9B4C8` | sporedni tekst |
| `--cyan` | `#4FD1FF` | impulsi, linkovi, „Re“ u logu |
| `--violet` | `#8B7CFF` | neuroni, „Search“ u logu |
| `--amber` | `#FFB86B` | oznake „Dostupno prije odobrenja“ i „Inovacija“ |

- **Logo**: „Neu“ (težina 500), „Re“ cijan (700), „Search“ gradijent cijan → ljubičasta (700).
- **Fontovi** (Fontsource, bez poziva ka Google Fonts): naslovi Space Grotesk Variable, tekst Inter Variable. Provjeri č, ć, š, ž, đ i velika slova. `npm install @fontsource-variable/inter @fontsource-variable/space-grotesk`.
- **Čitljivost**: osnovni font 18px, visina reda 1.6, kontrast najmanje 4.5:1.
- **Razmaci**: skala 4, 8, 12, 16, 24, 32, 48, 64 px. Jedno zaobljenje za kartice (20px), jedno za dugmad (12px). Ikonice samo `lucide-react`, jednake debljine linije.

### Izbjegavaj „AI generisan“ izgled

- **Bez kurziva** na hover-u, pri selekciji ili fokusu, i bez kurzivnih serif riječi umetnutih u naslove.
- Bez emoji u interfejsu.
- Gradijent samo u logu i na glavnom dugmetu.
- Stakleni efekat (`backdrop-filter`) samo na navigaciji i karticama rezultata.
- Bez ukrasnih „sparkle“ ikona, generičkih ilustracija, izmišljenih brojeva, recenzija ili citata.
- Bez praznih marketinških fraza („Otključajte moć…“). Tekst je konkretan i kratak.
- Animacije su **samo one navedene ispod**.

### Animacije teksta (`src/components/anim/`)

1. **`NeuroTitle`**: slova naslova se pojavljuju jedno po jedno (razmak 0.03 s), iz zamućenja u oštro. Na desktopu slova **reaguju na blizinu miša**: bliže slovo je deblje (variable font osa `wght` 400 → 800), malo veće i sa cijan sjajem. Glatko preko `useSpring` i motion vrijednosti, bez React re-rendera pri pokretu miša. Na telefonu samo uvodna animacija. `aria-label` sa cijelim tekstom, slova `aria-hidden`.
2. **`RevealWords`**: slogan se otkriva riječ po riječ.
3. **`CountUp`**: brojevi broje od 0 kad uđu u ekran.
4. **`MagneticButton`**: dugme „Pronađi informacije“ blago prati kursor.
5. Sekcije se pojavljuju pri skrolu (jednom). Prelaz između stranica: fade + pomak 12px. Kartice rezultata: blagi nagib pri hover-u (najviše 6°), samo desktop.

**Smanjeno kretanje** (`useReducedMotion()`): bez animacija slova i bez 3D. Animacija nikad ne krije sadržaj duže od 0.8 s.

### 3D mreža neurona (`src/three/NeuralHero.jsx`, početna)

Učitana lijeno (`React.lazy` + `Suspense`), sa CSS gradijentom dok se učitava. **Sve proceduralno**, bez spoljnih modela i tekstura.
- 180 neurona (desktop) / 80 (telefon), u dva spojena elipsoida (hemisfere), jedan `instancedMesh`.
- Svaki neuron povezan sa 2–3 najbliža (`lineSegments`, providnost 0.15–0.3).
- Oko 40 svijetlih impulsa putuje po vezama; neuron zasvijetli kad impuls stigne.
- Klik ili dodir pokreće talas impulsa iz najbližeg neurona; kamera blago prati miš.
- `Bloom` (intensity ≈ 1.2, luminanceThreshold ≈ 0.2), spora rotacija.
- Performanse: `dpr={[1, 1.5]}`, `PerformanceMonitor` (manje neurona ili bez bloom-a ako FPS padne), pauza kad hero nije vidljiv ili je tab sakriven, `meshBasicMaterial`, bez senki. Platno `aria-hidden="true"`, ne blokira klik. Bez WebGL-a → gradijent.

### 3D neuron (`src/three/Neuron3D.jsx`, „Kako radi“ i „Budimo server“)

- Soma: sfera blago deformisana šumom, pulsira.
- Dendriti: 6–8 grana (`TubeGeometry` po `CatmullRomCurve3`), 1–2 nivoa grananja.
- Akson sa mijelinskim omotačem (kapsule sa razmacima, Ranvijeovi čvorovi).
- Akcioni potencijal svakih ~2.5 s putuje niz akson i „skače“ sa čvora na čvor.
- Sinapsa: na kraju aksona izlijeću sitne čestice.
- `OrbitControls` sa `autoRotate`; na telefonu bez zuma. Oznake na crnogorskom (drei `Html`), mogu se isključiti.

## Konfiguracija

`backend/.env.example`:

```
DATABASE_URL=sqlite:///./neuresearch.db
NCBI_EMAIL=
NCBI_API_KEY=
TRANSLATION_PROVIDER=none
GOOGLE_TRANSLATE_API_KEY=
DEEPL_API_KEY=
TRANSLATION_TARGET_LANG=bs
TRANSLATION_MONTHLY_CHAR_LIMIT=450000
ADMIN_TOKEN=promijeni-me
CORS_ORIGINS=http://localhost:5173
ENABLE_SCHEDULER=false
COLLECT_HOUR=3
```

`frontend/.env.example`:

```
VITE_API_URL=http://localhost:8000
```

Nikad ne upisuj ključeve ni tokene u kod niti u git. `.env` mora biti u `.gitignore`.

## Komande

```
# backend
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m app.collector.run          # jednokratno prikupljanje
python -m app.seed_demo              # rezerva: punjenje iz samples/
uvicorn app.main:app --reload        # http://localhost:8000, dokumentacija na /docs
pytest

# frontend
cd frontend
npm install
npm run dev                          # http://localhost:5173
npm run build
```

## Objava (besplatno, bez kartice)

```
GitHub Actions (1x dnevno) ──> javni API-ji ──> Neon baza <── Render (FastAPI) <── Vercel (React)
```

Ograničenja koja važe:
- **Render free** zaspi nakon 15 minuta bez posjeta (buđenje oko minut), ima 512 MB RAM-a, nema trajni disk i može se restartovati u bilo kom trenutku.
- **Neon free** uspava bazu nakon 5 minuta bez upita, što je poželjno: besplatni plan ima 100 CU-sati mjesečno, a baza koja nikad ne spava potroši ih za oko dvije nedjelje i tada se gasi do kraja mjeseca. Zato UptimeRobot zove `/api/health` (ne dira bazu), nikad `/api/status`. Sesija baze se uvijek zatvara poslije zahtjeva (otvorena transakcija sprečava uspavljivanje).
- **GitHub Actions**: zakazano pokretanje može kasniti ili izostati (uvijek postoji **Run workflow**). U javnom repozitorijumu GitHub gasi zakazane workflow-e nakon 60 dana bez aktivnosti; tada u kartici Actions klikni „Enable workflow“.

### Backend (za objavu)

1. `requirements.txt`: `psycopg[binary]`.
2. `db.py`: ako `DATABASE_URL` počinje sa `postgres://` ili `postgresql://`, pretvori prefiks u `postgresql+psycopg://`; za PostgreSQL `create_engine(url, pool_pre_ping=True, pool_recycle=300)`, za SQLite `connect_args={"check_same_thread": False}`. Tabele se kreiraju pri pokretanju. Promjenljive okruženja imaju prednost nad `.env`.
3. CORS: `CORS_ORIGINS` je lista odvojena zarezima, plus `allow_origin_regex=r"https://neuresearch.*\.vercel\.app"`.
4. APScheduler se uključuje samo ako je `ENABLE_SCHEDULER=true` (na Render-u `false`).
5. `render.yaml` u korijenu:

```yaml
services:
  - type: web
    name: neuresearch-api
    runtime: python
    plan: free
    region: frankfurt
    rootDir: backend
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn app.main:app --host 0.0.0.0 --port $PORT
    healthCheckPath: /api/health
    envVars:
      - key: PYTHON_VERSION
        value: "3.12.8"        # ista verzija kao lokalno (python --version)
      - key: DATABASE_URL
        sync: false
      - key: NCBI_EMAIL
        sync: false
      - key: ADMIN_TOKEN
        generateValue: true
      - key: TRANSLATION_PROVIDER
        value: none
      - key: CORS_ORIGINS
        value: https://neuresearch.vercel.app,http://localhost:5173
      - key: ENABLE_SCHEDULER
        value: "false"
```

### Frontend (za objavu)

1. `frontend/vercel.json` (bez njega osvježavanje na `/pretraga` daje 404):
   ```json
   { "rewrites": [{ "source": "/(.*)", "destination": "/index.html" }] }
   ```
2. `api.js` čita `import.meta.env.VITE_API_URL` i skida kosu crtu sa kraja. U kodu nigdje nema `localhost`.
3. `npm run build` mora proći bez greške.

### Prikupljanje podataka (GitHub Actions)

Workflow `.github/workflows/collect.yml`, ime „Prikupljanje podataka“:
- Okidači: `schedule` (`cron: "30 2 * * *"`) i `workflow_dispatch`.
- `concurrency: { group: collect, cancel-in-progress: false }`, `timeout-minutes: 60`.
- Koraci: checkout → `actions/setup-python` (`cache: pip`) → `pip install -r backend/requirements.txt` → u `backend`: `python -m app.collector.run`.
- Secrets: `DATABASE_URL`, `NCBI_EMAIL`, `NCBI_API_KEY`, `TRANSLATION_PROVIDER` i ključ za prevod. Ako je `gh` ulogovan, postavi ih sa `gh secret set` iz `backend/.env`; ako nije, reci čovjeku koje da doda ručno (Settings → Secrets and variables → Actions).

**Otpornost sakupljača na prekide:**
1. Commit poslije svake bolesti i svakog izvora.
2. Upsert svuda; ponovno pokretanje ne pravi duplikate.
3. Ništa se ne briše prije nego što stignu novi podaci.
4. Ako izvor za bolest vrati 0 zapisa ili manje od polovine prošlog broja, postojeći podaci ostaju; u `collection_runs` ide `warning`.
5. Zaključavanje: ako postoji `running` mlađi od 2 sata, novo pokretanje odustaje; status se uvijek završi (`try/finally`).
6. Inkrementalno: PubMed (od posljednjeg uspjeha), EMA (hash fajla), ClinicalTrials (po datumu izmjene ako radi), prevod (samo novi tekstovi).
7. Obrada stranicu po stranicu, bez držanja svega u memoriji.
8. Veličina baze (Neon 1 GB): obriši radove starije od 18 mjeseci i `collection_runs` starije od 90 dana; veličinu (`pg_database_size`) upiši u log.

### Koraci koje radi čovjek

Claude Code ovo ne može sam. Kad dođe do toga, **zastaje i piše tačno šta treba kliknuti**, pa čeka potvrdu.

**Prije početka:** GitHub repo `neuresearch` (javan, prazan), Neon projekat (region AWS Europe Central 1 / Frankfurt, Connect → isključi „Connection pooling“ → kopiraj connection string u `backend/.env` kao `DATABASE_URL`), nalozi na render.com, vercel.com i uptimerobot.com. Opciono `gh auth login`.

**Tokom faze 1:**
1. **Render** → New → **Blueprint** → izaberi repozitorijum → upiši `DATABASE_URL` i `NCBI_EMAIL` → Apply. Provjeri `/docs` i `/api/health`.
2. **Vercel** → Add New → Project → importuj repozitorijum → Project Name `neuresearch` → Root Directory `frontend` → Environment Variable `VITE_API_URL` = `https://<ime>.onrender.com` (bez `/` na kraju) → Deploy. Poslije promjene `VITE_` promjenljive uradi Redeploy. Za Vercel ne treba ništa instalirati.
3. Ako Vercel link nije `neuresearch.vercel.app`, na Render-u upiši stvarni link u `CORS_ORIGINS`.
4. **UptimeRobot** → New monitor → HTTP(s) → `https://<ime>.onrender.com/api/health` → 5 min.

## Redosljed izrade (one-shot)

Radi fazu po fazu. Poslije svake: pokreni build i testove, provjeri da radi, `git commit` sa jasnom porukom, `git push` i ažuriraj `PROGRESS.md` (šta je urađeno, šta slijedi, otvorena pitanja). Ako se rad prekine, nova sesija nastavlja iz `PROGRESS.md`. Na kraju svake faze ukratko napiši (na crnogorskom) šta je urađeno i kako da se provjeri. Vercel i Render sami ponovo objave aplikaciju na istom linku poslije svakog push-a, pa link može poslati čim faza 1 proradi.

1. **Kostur i objava**: folderi, `requirements.txt`, Vite React projekat, `.gitignore`, `.env.example`, README, izmjene za objavu (backend i frontend iz odjeljka „Objava“), `render.yaml`, `vercel.json`, workflow za prikupljanje, `/api/health`, `seed_demo.py`. Zatim koraci koje radi čovjek, pa prvo punjenje baze (lokalno sa Neon `DATABASE_URL` ili ručnim pokretanjem workflow-a). **Cilj: javni link koji radi.**
2. **Probni pozivi i baza znanja**: za svaku bolest (staru i novu) `countTotal` i provjera PubMed upita; uzorci odgovora u `samples/`; tačni EMA URL-ovi; tabela brojeva u `PROGRESS.md`; konačna lista bolesti; modeli, tabele, `diseases.py`, `treatment_categories.py`, `glossary.py`.
3. **Sakupljač**: `http.py`, `clinicaltrials.py` (tri prolaza), `pubmed.py` (tri upita), `ema.py`, `wikipedia.py`, `text_analysis.py`, `run.py` sa otpornošću iz odjeljka „Prikupljanje podataka“. Opcioni izvori (Europe PMC, CHMP/PRIME, MedlinePlus, CTIS) samo ako ostane vremena.
4. **Prevod**: rječnik i `translator.py` sa kešom, limitom i prioritetima; radi i sa `none`.
5. **Ekspertni sistem**: `rules.py`, `facts.py`, `engine.py`, `recommend.py` i testovi za svako pravilo.
6. **REST API**: svi endpoint-i, Pydantic šeme, CORS, brojač pretraga, ocjene.
7. **Frontend I**: dizajn tokeni i fontovi, animirana slova, Početna, Pretraga (3 koraka), Rezultati sa objašnjenjima i ocjenama, ekran „Budimo server“, podnožje.
8. **Frontend II**: Detalj studije, Bolesti, Bolest (dashboard, interesovanje javnosti), O projektu.
9. **3D**: `NeuralHero` na početnoj, `Neuron3D` i skrol priča na „Kako radi“.
10. **Završnica**: provjera iz liste ispod, README (opis, arhitektura, izvori, pokretanje, tim).

Ako vrijeme ponestaje, faze 1–8 su obavezne, a 9 (3D) se radi zadnja.

## Pravila kvaliteta

- Funkcije kratke i sa jasnim imenima; komentari tamo gdje logika nije očigledna (parsiranje API odgovora, pravila, obrada teksta).
- Parseri moraju podnijeti nedostajuća polja (`.get()` sa podrazumijevanim vrijednostima): mnoge studije nemaju fazu, lokacije, starosne granice ili datum.
- Datumi dolaze u različitim oblicima (`2026`, `2026-03`, `2026-03-15`); normalizuj ih.
- Korisniku ne prikazuj sirove greške; prikaži poruku na crnogorskom.
- Ne izmišljaj podatke: ako izvor ne vrati vrijednost, prikaži „nije navedeno“.
- Ne prikazuj korisniku stručne izraze bez objašnjenja (npr. „Expanded Access“, „intervencija“, „randomizovana“); stručni izraz smije stajati sitnije u zagradi uz jednostavan naziv.

## Šta ne raditi

- Ne koristi web scraping HTML stranica, blogove, forume ni društvene mreže.
- Ne pozivaj spoljne API-je ni servis za prevod iz frontend-a niti pri zahtjevu korisnika.
- Ne pokreći sakupljač na Render-u.
- Ne prekoračuj limite PubMed-a (3 zahtjeva u sekundi bez ključa) ni mjesečni limit prevoda.
- Ne čuvaj i ne loguj filtere iz pretrage; jedini izuzeci su anonimni brojač pretraga po bolesti i anonimne ocjene.
- Ne prikazuj oznaku „rijetka / česta“ u interfejsu.
- Ne formuliši rezultate kao medicinski savjet.
- Ne izmišljaj statistiku, ocjene ni broj posjeta.
- Ne stavljaj 3D na Rezultate, Detalj studije i Bolest.
- Ne dodaj naloge, plaćanje ni dodatne lične podatke bez izričitog zahtjeva tima.
- Ne mijenjaj logiku ekspertnog sistema zbog dizajna; ocjene korisnika ne utiču na relevantnost.
- Ne stavljaj ključeve ni tokene u kod, frontend ni na GitHub.

## Provjera prije slanja

- [ ] Vercel link radi u privatnom prozoru i na telefonu
- [ ] Pretraga vraća rezultate za stare i nove bolesti
- [ ] U filteru i rezultatima nigdje ne piše „rijetka“ ni „česta“
- [ ] Osvježavanje na `/pretraga` i `/bolest/alzheimer` ne daje 404
- [ ] U konzoli pregledača nema CORS greške
- [ ] `https://<ime>.onrender.com/docs` radi
- [ ] Ručno pokrenut workflow „Prikupljanje podataka“ završio je uspješno
- [ ] UptimeRobot zove `/api/health`, a ne `/api/status`
- [ ] Podnožje prikazuje datum posljednjeg ažuriranja
- [ ] Sa uključenim „reduce motion“ stranica radi bez animacija
- [ ] Repozitorijum je javan, a `.env` nije u njemu

## Šta poslati profesorima

```
Aplikacija:          https://neuresearch.vercel.app
Kod (GitHub):        https://github.com/stevanperovic06-star/neuresearch
API dokumentacija:   https://<ime>.onrender.com/docs

Napomena: aplikacija koristi besplatan hosting. Ako se podaci prvi put
učitavaju duže, server se budi – sačekajte do jednog minuta.
```

