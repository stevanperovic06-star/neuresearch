import { Suspense, lazy, useEffect, useRef, useState } from "react";
import { useInView, useReducedMotion } from "motion/react";
import { api } from "../api.js";
import Reveal from "../components/anim/Reveal.jsx";

const Neuron3D = lazy(() => import("../three/Neuron3D.jsx"));
const FOCUS = ["dendrites", "soma", "axon", "synapse"];   // činjenice -> dendriti, pravila -> soma, zaključivanje -> akson, objašnjenje -> sinapsa

function Step({ index, title, text, onActive }) {
  const ref = useRef(null);
  const inView = useInView(ref, { margin: "-45% 0px -45% 0px" });
  useEffect(() => { if (inView) onActive(index); }, [inView, index, onActive]);
  return <div ref={ref} className="card" style={{ minHeight: "42vh", display: "flex", flexDirection: "column", justifyContent: "center", marginBottom: 24 }}><h2>{title}</h2><p>{text}</p></div>;
}

const STEPS = [
  ["1. Činjenice", "Iz vaših filtera i iz podataka o studiji, lijeku ili radu pravimo činjenice: starost, pol, područje, faza, vrsta liječenja."],
  ["2. Pravila", "Pravila su napisana kao „ako … onda …“ i na crnogorskom su opisana dolje. Svako pravilo ima oznaku."],
  ["3. Zaključivanje", "Pravila se primjenjuju na činjenice dok se ne pojave novi zaključci. Zaključak jednog pravila može aktivirati drugo."],
  ["4. Objašnjenje", "Uz svaki rezultat možete otvoriti „Zašto vidim ovo?“ i vidjeti koja su se pravila aktivirala."],
];

export default function HowItWorks() {
  const [rules, setRules] = useState(null);
  const [active, setActive] = useState(0);
  const reduce = useReducedMotion();
  useEffect(() => { api("/api/rules").then(setRules).catch(() => setRules([])); }, []);
  return (
    <div className="container">
      <h1 style={{ fontSize: "2.2rem" }}>Kako radi</h1>
      <div className="story">
        {!reduce && (
          <div className="story-3d" aria-hidden="true">
            <Suspense fallback={<div className="pulse" />}><Neuron3D focus={FOCUS[active]} /></Suspense>
          </div>
        )}
        <div>{STEPS.map(([t, d], i) => <Step key={t} index={i} title={t} text={d} onActive={setActive} />)}</div>
      </div>
      <Reveal className="section"><h2>Klasifikacija bolesti</h2>
        <p>Bolest se u bazi znanja vodi kao rijetka ako pogađa manje od 1 na 2.000 osoba (definicija Evropske unije). To koristimo samo interno: za malobrojne bolesti tražimo studije u cijelom svijetu i uključujemo lijekove u razvoju. Korisniku se ta oznaka ne prikazuje.</p></Reveal>
      <Reveal className="section"><h2>Kategorije liječenja</h2>
        <p>Svaka terapija se svrstava prema ključnim riječima u nazivu i opisu, pa tek onda prema vrsti iz registra: lijekovi, ciljani biološki lijekovi, genske i ćelijske terapije, stimulacija mozga i nerava, procedure i zahvati, rehabilitacija, digitalne terapije, ishrana i dodaci.</p></Reveal>
      <Reveal className="section"><h2>Ocjene korisnika</h2><p>Ocjene korisnosti ne utiču na relevantnost. Relevantnost određuju isključivo pravila ispod.</p></Reveal>
      <section className="section"><h2>Sva pravila</h2>
        {!rules && <p className="muted">Učitavanje…</p>}
        {rules?.map((r) => <p key={r.id} className="card" style={{ padding: "12px 24px" }}><strong>{r.id}</strong>: {r.opis}</p>)}
      </section>
    </div>
  );
}
