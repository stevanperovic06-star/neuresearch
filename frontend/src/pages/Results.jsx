import { useEffect, useState } from "react";
import { Link, Navigate, useLocation } from "react-router-dom";
import { api } from "../api.js";
import ResultCard from "../components/ResultCard.jsx";
import Reveal from "../components/anim/Reveal.jsx";
import NeuroLoader from "../components/anim/NeuroLoader.jsx";

const FB = { study: "study", medicine: "medicine", article: "article" };

export default function Results() {
  const { state } = useLocation();
  const [data, setData] = useState(null);
  const [error, setError] = useState(false);
  const [fb, setFb] = useState({});

  useEffect(() => {
    if (!state?.profile) return;
    api("/api/recommendations", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(state.profile) })
      .then(async (d) => {
        setData(d);
        // procenat korisnosti (samo za stavke sa bar 5 ocjena)
        const ids = {};
        d.sections.forEach((s) => s.items.forEach((i) => { if (FB[i.kind]) (ids[FB[i.kind]] ||= []).push(i.id); }));
        const out = {};
        for (const [type, list] of Object.entries(ids)) {
          try { Object.assign(out, Object.fromEntries(Object.entries(await api(`/api/feedback?item_type=${type}&ids=${encodeURIComponent(list.slice(0, 100).join(","))}`)).map(([k, v]) => [`${type}:${k}`, v]))); } catch { /* bez procenta */ }
        }
        setFb(out);
      })
      .catch(() => setError(true));
  }, [state]);

  if (!state?.profile) return <Navigate to="/pretraga" replace />;
  return (
    <div className="container">
      <h1 style={{ fontSize: "2.2rem" }}>Rezultati: {state.label}</h1>
      <p><Link to="/pretraga">Promijeni pretragu</Link></p>
      {error && <div className="card">Rezultati trenutno nisu dostupni. Pokušajte ponovo za nekoliko minuta.</div>}
      {!data && !error && <NeuroLoader label="Tražimo za vas…" />}
      {data && (
        <>
          <p className="disclaimer">{data.disclaimer}</p>
          {data.area_note && <p className="note">{data.area_note}</p>}
          {data.sections.map((s) => (
            <Reveal as="section" className="section" key={s.id}>
              <h2>{s.title} <span className="muted" style={{ fontSize: "1rem" }}>({s.count})</span></h2>
              {s.items.length === 0 && <p className="muted">Za izabrane filtere trenutno nema rezultata.</p>}
              {s.items.map((i) => <ResultCard key={`${s.id}-${i.id}`} item={i} summary={fb[`${i.kind}:${i.id}`]} />)}
            </Reveal>
          ))}
        </>
      )}
    </div>
  );
}
