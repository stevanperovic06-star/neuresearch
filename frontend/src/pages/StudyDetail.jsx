import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { MapContainer, TileLayer, CircleMarker } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import { ExternalLink } from "lucide-react";
import { api } from "../api.js";
import NeuroLoader from "../components/anim/NeuroLoader.jsx";

export default function StudyDetail() {
  const { nctId } = useParams();
  const [s, setS] = useState(null);
  const [err, setErr] = useState(false);
  const [orig, setOrig] = useState(false);
  useEffect(() => { api(`/api/studies/${nctId}`).then(setS).catch(() => setErr(true)); }, [nctId]);
  if (err) return <div className="container"><p>Studija nije pronađena ili podaci trenutno nisu dostupni.</p><Link to="/pretraga">Nazad na pretragu</Link></div>;
  if (!s) return <NeuroLoader label="Učitavanje…" />;
  const pts = s.locations.filter((l) => l.lat != null && l.lon != null);
  const sm = s.summary;
  return (
    <div className="container">
      <h1 style={{ fontSize: "2rem" }}>{orig ? s.title.original : s.title.text}</h1>
      <p>
        <span className="badge">{s.status}</span>
        {s.available_before_approval && <span className="badge badge-amber">Dostupno prije odobrenja</span>}
        {s.phases.map((p) => <span className="badge" key={p}>{p}</span>)}
      </p>
      {s.title.machine_translated
        ? <p className="muted small">Mašinski prevod – moguće su manje greške. <button className="linkbtn" onClick={() => setOrig(!orig)}>{orig ? "Prikaži prevod" : "Prikaži original"}</button></p>
        : <p className="muted small">Prevod trenutno nije dostupan; prikazan je engleski original.</p>}
      <section className="section card"><h2>Opis</h2><p>{sm.text || "nije navedeno"}</p></section>
      <section className="card"><h2>Uslovi učešća</h2>
        <p>Starost: {s.min_age} – {s.max_age}. Pol: {s.sex}.</p>
        <details><summary>Puni kriterijumi</summary><pre style={{ whiteSpace: "pre-wrap", fontFamily: "inherit" }}>{s.eligibility}</pre></details>
        <p className="note">Možda ispunjavate osnovne uslove; o učešću odlučujete sa svojim ljekarom i timom studije.</p>
      </section>
      <section className="section card"><h2>Terapije u studiji</h2>
        {s.treatments.length === 0 ? <p className="muted">nije navedeno</p> : <ul>{s.treatments.map((t, i) => <li key={i}>{t.name} <span className="muted small">({t.category || t.type})</span></li>)}</ul>}
        {s.procedure_note && <p className="note">{s.procedure_note}</p>}
      </section>
      <section className="card"><h2>Sponzor</h2><p>{s.sponsor}</p></section>
      <section className="section card"><h2>Lokacije</h2>
        {s.locations.length === 0 ? <p className="muted">nije navedeno</p> : <p className="muted small">{[...new Set(s.locations.map((l) => `${l.city ? l.city + ", " : ""}${l.country}`))].slice(0, 20).join(" · ")}</p>}
        {pts.length > 0 && (
          <MapContainer className="map" center={[pts[0].lat, pts[0].lon]} zoom={3} scrollWheelZoom={false}>
            <TileLayer attribution="&copy; OpenStreetMap" url="https://tile.openstreetmap.org/{z}/{x}/{y}.png" />
            {pts.slice(0, 200).map((l, i) => <CircleMarker key={i} center={[l.lat, l.lon]} radius={5} pathOptions={{ color: "#4FD1FF" }} />)}
          </MapContainer>
        )}
      </section>
      <p><a className="btn btn-primary" href={s.url} target="_blank" rel="noreferrer">Otvori na ClinicalTrials.gov <ExternalLink size={16} aria-hidden="true" /></a></p>
    </div>
  );
}
