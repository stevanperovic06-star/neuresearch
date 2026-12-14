import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api.js";
import Reveal from "../components/anim/Reveal.jsx";
import NeuroLoader from "../components/anim/NeuroLoader.jsx";

export default function Diseases() {
  const [groups, setGroups] = useState(null);
  const [err, setErr] = useState(false);
  useEffect(() => { api("/api/diseases").then(setGroups).catch(() => setErr(true)); }, []);
  return (
    <div className="container">
      <h1 style={{ fontSize: "2.2rem" }}>Bolesti</h1>
      {err && <p className="muted">Spisak bolesti trenutno nije dostupan. Pokušajte ponovo za nekoliko minuta.</p>}
      {!groups && !err && <NeuroLoader label="Učitavanje…" />}
      {groups?.map((g) => (
        <Reveal as="section" className="section" key={g.category}>
          <h2>{g.category}</h2>
          <div className="grid grid-2">
            {g.diseases.map((d) => <Link key={d.slug} to={`/bolest/${d.slug}`} className="card" style={{ textDecoration: "none", color: "inherit" }}>{d.name_me}</Link>)}
          </div>
        </Reveal>
      ))}
    </div>
  );
}
