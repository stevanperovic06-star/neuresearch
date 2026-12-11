import { useEffect, useState } from "react";
import { api } from "../api.js";
import Reveal from "../components/anim/Reveal.jsx";

const STEPS = [
  ["1. Činjenice", "Iz vaših filtera i iz podataka o studiji, lijeku ili radu pravimo činjenice: starost, pol, područje, faza, vrsta liječenja."],
  ["2. Pravila", "Pravila su napisana kao „ako … onda …“ i na crnogorskom su opisana dolje. Svako pravilo ima oznaku."],
  ["3. Zaključivanje", "Pravila se primjenjuju na činjenice dok se ne pojave novi zaključci. Zaključak jednog pravila može aktivirati drugo."],
  ["4. Objašnjenje", "Uz svaki rezultat možete otvoriti „Zašto vidim ovo?“ i vidjeti koja su se pravila aktivirala."],
];

export default function HowItWorks() {
  const [rules, setRules] = useState(null);
  useEffect(() => { api("/api/rules").then(setRules).catch(() => setRules([])); }, []);
  return (
    <div className="container">
      <h1 style={{ fontSize: "2.2rem" }}>Kako radi</h1>
      {STEPS.map(([t, d]) => <Reveal key={t} className="card section"><h2>{t}</h2><p>{d}</p></Reveal>)}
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
