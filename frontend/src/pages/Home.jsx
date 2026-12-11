import { Suspense, lazy, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, Search, ListChecks, MessageSquareText } from "lucide-react";
import { useReducedMotion } from "motion/react";
import { api } from "../api.js";
import NeuroTitle from "../components/anim/NeuroTitle.jsx";
import RevealWords from "../components/anim/RevealWords.jsx";
import MagneticButton from "../components/anim/MagneticButton.jsx";
import Reveal from "../components/anim/Reveal.jsx";
import InterestList from "../components/InterestList.jsx";

const NeuralHero = lazy(() => import("../three/NeuralHero.jsx"));

const STEPS = [
  [Search, "Izaberite bolest", "Recite ko ste i za koju bolest tražite informacije."],
  [ListChecks, "Unesite osnovne podatke", "Starost, pol i područje, da vidimo za koje studije možda ispunjavate uslove."],
  [MessageSquareText, "Pročitajte rezultate", "Uz svaki rezultat piše zašto ga prikazujemo."],
];
const SOURCES = [
  ["ClinicalTrials.gov", "registar kliničkih studija"], ["PubMed", "naučni radovi"],
  ["Evropska agencija za lijekove", "lijekovi odobreni u EU"], ["Wikipedia", "broj pregleda članaka (interesovanje javnosti)"],
];

export default function Home() {
  const reduce = useReducedMotion();
  const [interest, setInterest] = useState(null);
  const [trends, setTrends] = useState([]);
  useEffect(() => {
    api("/api/public-interest").then((d) => setInterest(d.items)).catch(() => setInterest([]));
    api("/api/search-trends").then((d) => setTrends(d.items)).catch(() => {});
  }, []);
  return (
    <>
      <section className="hero">
        <div className="hero-bg" aria-hidden="true">
          {!reduce && <Suspense fallback={null}><NeuralHero /></Suspense>}
        </div>
        <div className="container hero-content">
          <NeuroTitle className="hero-title" parts={[{ text: "Neu" }, { text: "Re", className: "re" }, { text: "Search", className: "search" }]} />
          <RevealWords className="hero-slogan" text="Svako neurološko istraživanje, na jednom mjestu" />
          <MagneticButton><Link to="/pretraga" className="btn btn-primary">Pronađi informacije <ArrowRight size={18} strokeWidth={2} aria-hidden="true" /></Link></MagneticButton>
        </div>
      </section>
      <div className="container">
        <Reveal className="section">
          <h2>Interesovanje javnosti</h2>
          {interest === null ? <p className="muted">Učitavanje…</p> : <InterestList items={interest} />}
        </Reveal>
        {trends.length > 0 && (
          <Reveal className="section">
            <h2>Najčešće pretraživano na NeuReSearch</h2>
            <ul>{trends.map((t) => <li key={t.slug}><Link to={`/pretraga?bolest=${t.slug}`}>{t.name_me}</Link></li>)}</ul>
          </Reveal>
        )}
        <Reveal className="section">
          <h2>Kako radi</h2>
          <div className="grid grid-3">
            {STEPS.map(([Icon, title, text], i) => (
              <div className="card" key={title}>
                <Icon size={28} strokeWidth={1.75} color="var(--cyan)" aria-hidden="true" />
                <h3>{i + 1}. {title}</h3><p className="muted">{text}</p>
              </div>
            ))}
          </div>
          <p style={{ marginTop: 16 }}><Link to="/kako-radi">Detaljnije o tome kako sistem zaključuje</Link></p>
        </Reveal>
        <Reveal className="section">
          <h2>Izvori podataka</h2>
          <div className="grid grid-2">
            {SOURCES.map(([n, d]) => <div className="card" key={n}><h3>{n}</h3><p className="muted">{d}</p></div>)}
          </div>
        </Reveal>
      </div>
    </>
  );
}
