import { useEffect, useState } from "react";
import { onWaking } from "../api.js";

import NeuroLoader from "./anim/NeuroLoader.jsx";

// Prikazuje se kad prvi zahtjev traje duže od 3 s.
export default function ServerWaking() {
  const [waking, setWaking] = useState(false);
  useEffect(() => onWaking(setWaking), []);
  if (!waking) return null;
  return (
    <div role="status" className="card waking">
      <NeuroLoader size={56} />
      <div><strong>Budimo server…</strong><div className="muted small">Prvo učitavanje može trajati do jednog minuta.</div></div>
    </div>
  );
}
