import { useState } from "react";
import { Link } from "react-router-dom";
import { motion, useMotionValue, useSpring, useReducedMotion } from "motion/react";
import { ExternalLink } from "lucide-react";
import Feedback from "./Feedback.jsx";

const AMBER = new Set(["Dostupno prije odobrenja", "Inovacija"]);
const FB_TYPE = { study: "study", medicine: "medicine", article: "article" };

function Abstract({ t }) {
  const [orig, setOrig] = useState(false);
  return (
    <details>
      <summary>Pročitaj sažetak ovdje</summary>
      <p style={{ whiteSpace: "pre-wrap" }}>{orig ? t.original : t.text}</p>
      {t.machine_translated && <p className="muted small">Mašinski prevod – moguće su manje greške. <button className="linkbtn" onClick={() => setOrig(!orig)}>{orig ? "Prikaži prevod" : "Prikaži original"}</button></p>}
      {!t.machine_translated && <p className="muted small">Prevod trenutno nije dostupan; prikazan je engleski original.</p>}
    </details>
  );
}

function Title({ t }) {
  const [orig, setOrig] = useState(false);
  return (
    <>
      <h3>{orig ? t.original : t.text}</h3>
      {t.machine_translated && <p className="muted small">Mašinski prevod – moguće su manje greške. <button className="linkbtn" onClick={() => setOrig(!orig)}>{orig ? "Prikaži prevod" : "Prikaži original"}</button></p>}
      {!t.machine_translated && t.original && <p className="muted small">Prevod trenutno nije dostupan; prikazan je engleski original.</p>}
    </>
  );
}

export default function ResultCard({ item, summary }) {
  const [why, setWhy] = useState(false);
  const reduce = useReducedMotion();
  const fine = typeof window !== "undefined" && window.matchMedia?.("(hover: hover) and (pointer: fine)").matches;
  const rx = useSpring(useMotionValue(0), { stiffness: 200, damping: 20 }), ry = useSpring(useMotionValue(0), { stiffness: 200, damping: 20 });
  const tilt = !reduce && fine;
  const detail = item.kind === "study" ? `/studija/${item.id}` : null;

  return (
    <motion.article className="card glass result-card"
      style={tilt ? { rotateX: rx, rotateY: ry, transformPerspective: 900 } : undefined}
      onPointerMove={tilt ? (e) => { const r = e.currentTarget.getBoundingClientRect();   // nagib najviše 6°
        ry.set(((e.clientX - r.left) / r.width - 0.5) * 12); rx.set(-((e.clientY - r.top) / r.height - 0.5) * 12); } : undefined}
      onPointerLeave={tilt ? () => { rx.set(0); ry.set(0); } : undefined}>
      <div className="result-meta">
        <span className={`badge ${item.relevance === "high" ? "badge-cyan" : ""}`}>Relevantnost: {item.relevance_me.toLowerCase()}</span>
        {item.labels.map((l) => <span key={l} className={`badge ${AMBER.has(l) ? "badge-amber" : "badge-violet"}`}>{l}</span>)}
        {item.status && <span className="badge">{item.status}</span>}
        {(item.categories || []).map((c) => <span className="badge" key={c}>{c}</span>)}
      </div>
      <Title t={item.title} />
      {item.indication && <p className="muted">{item.indication.text}</p>}
      {item.phases?.length > 0 && <p className="small muted">Faza: {item.phases.join(", ")}{item.sponsor ? ` · Sponzor: ${item.sponsor}` : ""}</p>}
      {item.journal && <p className="small muted">{item.journal}{item.date ? ` · ${item.date}` : ""}</p>}
      {item.abstract && <Abstract t={item.abstract} />}
      {item.notes.map((n) => <div className="note" key={n}>{n}</div>)}
      {item.eligibility && <details><summary>Puni uslovi učešća</summary><pre style={{ whiteSpace: "pre-wrap", fontFamily: "inherit" }}>{item.eligibility}</pre></details>}
      <p style={{ marginBottom: 0 }}>
        <button className="linkbtn" aria-expanded={why} onClick={() => setWhy(!why)}>Zašto vidim ovo?</button>
        {" · "}
        {detail && <><Link to={detail}>Detalji</Link>{" · "}</>}
        {item.url && <a href={item.url} target="_blank" rel="noreferrer">Izvor <ExternalLink size={14} aria-hidden="true" /></a>}
      </p>
      {why && <ul className="why">{item.why.map((w) => <li key={w.id}><strong>{w.id}</strong>: {w.opis}</li>)}</ul>}
      {FB_TYPE[item.kind] && <Feedback type={FB_TYPE[item.kind]} id={item.id} summary={summary} />}
    </motion.article>
  );
}
