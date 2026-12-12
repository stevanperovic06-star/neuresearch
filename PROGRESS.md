# PROGRESS

## Faza 1 – kostur i objava (GOTOVA)
Urađeno:
- Backend: `psycopg`, pretvaranje `postgres://` prefiksa, `pool_pre_ping`, CORS regex za Vercel, `GET /`, `GET /api/health` (bez baze), scheduler samo uz `ENABLE_SCHEDULER=true`, `/api/admin/collect` vraća 202, `seed_demo.py`, testovi (3).
- Backend ide na Vercel (projekat `neuresearch-api`, Root Directory `backend`, `backend/index.py`) umjesto Rendera, po odluci korisnika; `render.yaml` obrisan. Workflow: `.github/workflows/collect.yml`.
- Frontend prebačen na React + Vite (stari HTML obrisan): `vercel.json`, `api.js` (VITE_API_URL, 3 pokušaja, timeout 70 s), `ServerWaking`, tokeni.
- Obrisan ARHITEKTURA.md i stari HTML frontend.

Objava: frontend https://neuresearch-lgps.vercel.app, API https://neuresearch-api.vercel.app (Vercel), baza Neon, GitHub Secrets postavljeni (DATABASE_URL, NCBI_EMAIL, TRANSLATION_PROVIDER; NCBI_API_KEY prazan). Prvo punjenje (stari sakupljač, 6 bolesti) uspjelo. Workflow `Prikupljanje podataka` pokrenut ručno.

Otvorena pitanja:
- Lozinka Neon baze je bila u chatu; preporuka: Reset password u Neon-u pa ažurirati `.env`, Vercel i GitHub Secret.
- Stari sakupljač (`collector/run.py`) se prepisuje u fazi 3.

## Faza 2 – probni pozivi i baza znanja (GOTOVA)
Provjera (ClinicalTrials `countTotal`, statusi RECRUITING+NOT_YET_RECRUITING; PubMed broj rezultata), skripta `python -m app.collector.probe_diseases`:

| slug | aktivne studije | PubMed | odluka |
|---|---|---|---|
| alzheimer | 849 | 147168 | ostaje |
| parkinson | 891 | 97689 | ostaje |
| als | 230 | 27466 | ostaje |
| huntington | 48 | 15085 | ostaje |
| multiple-sclerosis | 593 | 79654 | ostaje |
| nmosd | 71 | 5473 | ostaje |
| myasthenia-gravis | 127 | 18603 | ostaje |
| sma | 94 | 7668 | ostaje |
| duchenne | 79 | 8673 | ostaje |
| epilepsy | 464 | 139796 | ostaje |
| dravet | 23 | 2098 | ostaje |
| stroke | 2402 | 207466 | ostaje |
| migraine | 270 | 36150 | ostaje |
| friedreich | 25 | 3020 | ostaje |
| lennox-gastaut | 8 | 666 | IZBAČENA (<10) |
| tuberous-sclerosis | 27 | 7269 | ostaje |
| nf1 | 62 | 11608 | ostaje |
| hattr | 92 | 3458 | ostaje |
| cidp | 45 | 2394 | ostaje |
| msa | 119 | 4891 | ostaje |
| psp | 41 | 3601 | ostaje |
| ftd | 112 | 6276 | ostaje |
| narcolepsy | 38 | 4823 | ostaje |
| dm1 | 42 | 6050 | ostaje |
| fshd | 22 | 1296 | ostaje |
| sca | 58 | 8358 | ostaje |
| cmt | 77 | 4968 | ostaje |
| mogad | 23 | 2099 | ostaje |
| angelman | 9 | 1568 | IZBAČENA (<10) |
| rett | 16 | 3308 | ostaje |
| mld | 9 | 1399 | IZBAČENA (<10) |
| cln2 | 4 | 330 | IZBAČENA (<10) |

Konačna lista: 28 bolesti. Svi PubMed upiti (uključujući `[tiab]`) vraćaju rezultate.

EMA (provjereno): JSON fajlovi (UTC, ažuriraju se 2x dnevno):
- Lijekovi: https://www.ema.europa.eu/en/documents/report/medicines-output-medicines_json-report_en.json (rječnik `{meta, data[]}`, 2778 zapisa, datumi u obliku `dd/mm/yyyy`, polja npr. `ema_product_number`, `medicine_status`, `opinion_status`, `therapeutic_area_mesh`, `therapeutic_indication` (sa `&nbsp;`), `orphan_medicine`, `prime_priority_medicine`, `european_commission_decision_date`, `medicine_url`).
- Lijekovi siročad: https://www.ema.europa.eu/en/documents/report/medicines-output-orphan_designations-json-report_en.json (`medicine_name`, `active_substance`, `intended_use`, `status`, `date_of_designation_or_refusal`, `orphan_designation_url`).
- Zaključak za opcione izvore: CHMP pozitivna mišljenja SU u istom fajlu (`medicine_status = "Opinion"`, `opinion_status = "Positive"`, 31 zapis), a PRIME je polje `prime_priority_medicine`. Pravilo T7 je dakle izvodljivo bez dodatnog izvora.
- Uzorci: `backend/samples/ema_medicines.json`, `ema_orphans.json`.

Urađeno: `knowledge/diseases.py`, `treatment_categories.py`, `glossary.py`, svi modeli i tabele iz specifikacije, automatsko dodavanje kolona (`db._add_missing_columns`, radi i na Neon-u), 23 testa.
Slijedi: faza 3 (sakupljač).

## Faza 4 – prevod (GOTOVA)
`translation/translator.py`: provajder `google | deepl | none`, keš po SHA-256 u `translations`, mjesečni limit (`translation_usage`), prioriteti 1–5, bosanski → crnogorski ispravke, radi i sa `none` (tada se prikazuje original). Uključeno u `collector/run.py` kao korak `translate`. Rječnik za strukturirana polja je u `knowledge/glossary.py`. 4 testa. DeepL za bosanski nije probno provjeren (nema ključa); trenutno `TRANSLATION_PROVIDER=none`, pa je prikaz na engleskom dok se ne doda `GOOGLE_TRANSLATE_API_KEY`.

## Faza 5 – ekspertni sistem (GOTOVA)
Četiri odvojena dijela: baza znanja `knowledge/rules.py` (+ `diseases.py`, `treatment_categories.py`), baza činjenica `expert/facts.py`, mehanizam zaključivanja `expert/engine.py` (ulančavanje unaprijed, svako pravilo najviše jednom po stavci), objašnjenje `expert/recommend.py` („Zašto vidim ovo?").
Pravila: K1–K4, P1–P8, T1–T5, T7–T9, E1–E2, I1–I5, U1–U2, S1 (T6 zamijenjeno sa T8). Pomoćna pravila (ne prikazuju se korisniku): P1x, P2x, P8b, T5n, T9m. 31 test, za svako pravilo slučaj kad se aktivira i kad ne.
Odluke tamo gdje CLAUDE.md nije precizan: (1) P7: „samo zdravi" se prepoznaje heuristikom (healthyVolunteers=true i uslovi ne pominju „patient" ni „diagnos"); (2) zapisi o ranom pristupu nemaju lokacije, pa za njih P3 ne isključuje; (3) filteri iz „Više opcija" (faza, kada počinje, koliko je novo, vrsta izvora) su filteri u `recommend.py`, a ne pravila; (4) kad su izabrane sve kategorije liječenja, T8 se ne primjenjuje; (5) preprinti (I5) imaju pravilo, ali podataka nema jer Europe PMC nije urađen.
Slijedi: faza 6 (REST API).

## Faza 6 – REST API (GOTOVA)
Svi endpoint-i iz CLAUDE.md: `/`, `/api/health` (bez baze), `/api/status` (sada `{last_success, sources}`), `/api/diseases` (grupisano po kategorijama, bez oznake učestalosti), `/api/diseases/{slug}`, `POST /api/recommendations` (filteri se ne čuvaju; samo anonimni brojač u `search_counts`), `/api/studies`, `/api/studies/{nct_id}`, `/api/therapies`, `/api/articles`, `/api/stats/{disease}`, `/api/public-interest`, `/api/search-trends` (prazno do 30 pretraga), `POST/GET /api/feedback` (30/h po IP u memoriji, procenat tek od 5 ocjena), `/api/rules`, `POST /api/admin/collect` (202). Testovi: 78 ukupno (`tests/test_api.py`: struktura, ne postoji „rijetka" u odgovoru, anonimnost brojača i ocjena).
Ispravka podataka: EMA polje `european_commission_decision_date` je datum posljednje odluke, pa su stari lijekovi izgledali kao novi; sada se koristi `marketing_authorisation_date` (prvo odobrenje). Obrada EMA fajla ima `PARSER_VERSION`, pa se ponovo obrađuje i kad je hash isti.
Napomena: stari frontend je koristio staru formu `/api/status` (niz); novi frontend koristi novu.

## Faze 7 i 8 – frontend (GOTOVE, 3D još privremeno)
Urađeno: dizajn tokeni i fontovi (Fontsource), `components/anim/` (NeuroTitle, RevealWords, CountUp, MagneticButton, Reveal), Layout sa prelazom stranica i podnožjem (datum ažuriranja iz `/api/status`, „Podaci možda nisu najnoviji“ poslije 3 dana), ServerWaking, ekrani: Početna, Pretraga (3 koraka sa sažetkom), Rezultati (odjeljci, „Zašto vidim ovo?“, mašinski prevod + original, ocjena korisnosti, nagib kartica), Detalj studije (mala mapa na dnu), Bolesti, Bolest (dashboard sa Chart.js, interesovanje javnosti), Kako radi (tekst + sva pravila iz `/api/rules`), O projektu.
Odstupanja: Space Grotesk Variable ima osu `wght` samo do 700, pa se slova NeuroTitle-a debljaju 400→700 (ne 800); uvodna animacija naslova traje ukupno ~0.4 s da sadržaj ne bude skriven duže od 0.8 s.
Poznato: dok je `TRANSLATION_PROVIDER=none`, naslovi su na engleskom uz poruku „Prevod trenutno nije dostupan“. Za crnogorski prevod treba `GOOGLE_TRANSLATE_API_KEY` (GitHub Secret) i `TRANSLATION_PROVIDER=google`.
Slijedi: faza 9 (3D: NeuralHero, Neuron3D, skrol priča).

## Faza 9 – 3D (GOTOVA)
`three/NeuralHero.jsx` (180/80 neurona, dvije hemisfere, veze 2–3 najbliža, ~40 impulsa, talas na klik/dodir, Bloom, `PerformanceMonitor`: prvo bez bloom-a pa manje neurona, pauza kad hero nije vidljiv ili je tab skriven, `aria-hidden`, bez WebGL-a ili uz „smanjeno kretanje“ ostaje CSS gradijent), `three/Neuron3D.jsx` (soma sa šumom, dendriti sa grananjem, akson sa mijelinom i Ranvijeovim čvorovima, akcioni potencijal svakih 2.5 s koji skače sa čvora na čvor, sinapsa sa česticama, oznake na crnogorskom, `OrbitControls` autoRotate, na telefonu bez zuma) i skrol priča na „Kako radi“ (činjenice → dendriti, pravila → soma, zaključivanje → akson, objašnjenje → sinapsa). Provjereno u Chromium-u (Playwright, softverski WebGL): stranice se učitavaju bez grešaka u konzoli, osim upozorenja drajvera za WebGL.

## Faza 10 – završnica (GOTOVA)
Stanje 12.12.2026.: aplikacija je objavljena (frontend `https://neuresearch-lgps.vercel.app`, API `https://neuresearch-api.vercel.app/docs`). Poslije faze 9 dodato: sažetak rada u aplikaciji, polje „Ključne riječi“ (post-filter, ne čuva se), tamne padajuće liste, ispravka preklapanja u listi bolesti, ubrzanje preporuka (jedan upit umjesto po stavci; Parkinson sa >100 s na ~3 s), aktivna supstanca kao naslov kad EMA nema naziv lijeka siročeta.
Prvo puno prikupljanje (workflow „Prikupljanje podataka“) završilo je uspješno za ~3 h; svih 28 bolesti ima studije u Neon bazi (najmanje Retov sindrom 16).
Provjera prije slanja: stranice `/pretraga`, `/bolest/alzheimer`, `/rezultati`, `/kako-radi`, `/o-projektu` daju 200 (nema 404 pri osvježavanju); `/docs` radi; API odgovori ne sadrže „rijetka/česta“ (oznaka je samo na „Kako radi“ kao objašnjenje klasifikacije); `.env` nije u git-u; podnožje čita `last_success` iz `/api/status`; pretraga vraća rezultate za stare i nove bolesti; CORS bez grešaka.
Otvoreno (zavisi od tima): promijeniti Neon lozinku (bila u čatu) i ažurirati `backend/.env`, Vercel env var i GitHub Secret `DATABASE_URL`; opciono `GOOGLE_TRANSLATE_API_KEY` + `TRANSLATION_PROVIDER=google` za prevod; imena članova tima u README i „O projektu“.
Preskočeni opcioni izvori: Europe PMC preprinti, MedlinePlus, CTIS, Orphanet, openFDA.
