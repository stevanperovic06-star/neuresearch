import { useState } from "react";
import { ThumbsUp, ThumbsDown } from "lucide-react";
import { api } from "../api.js";

// Ocjena korisnosti INFORMACIJE (ne terapije ni studije). Jedan glas po stavci po pregledaču (localStorage u try/catch).
const key = (type, id) => `nr_vote_${type}_${id}`;
function voted(type, id) { try { return localStorage.getItem(key(type, id)); } catch { return null; } }

export default function Feedback({ type, id, summary }) {
  const [done, setDone] = useState(() => voted(type, id) !== null);
  const [error, setError] = useState(false);

  async function send(useful) {
    try {
      await api("/api/feedback", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ item_type: type, item_id: id, useful }) });
      try { localStorage.setItem(key(type, id), String(useful)); } catch { /* privatni prozor: nema upisa */ }
      setDone(true);
    } catch { setError(true); }
  }
  return (
    <div className="feedback">
      {summary && <span>{summary.useful_percent}% korisnika smatra ovo korisnim ({summary.ratings} ocjena)</span>}
      {done ? <span>Hvala na ocjeni.</span> : (
        <>
          <span title="Ocjenjuje se korisnost informacije, ne terapija ni studija.">Da li vam je ova informacija bila korisna?</span>
          <button className="btn" onClick={() => send(true)}><ThumbsUp size={16} strokeWidth={1.75} aria-hidden="true" /> Da</button>
          <button className="btn" onClick={() => send(false)}><ThumbsDown size={16} strokeWidth={1.75} aria-hidden="true" /> Ne</button>
          {error && <span>Ocjena trenutno nije sačuvana.</span>}
        </>
      )}
    </div>
  );
}
