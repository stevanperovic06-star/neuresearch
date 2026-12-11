import { useEffect, useState } from "react";
import { onWaking } from "../api.js";

// Prikazuje se kad prvi zahtjev traje duže od 3 s (Render free zaspi poslije 15 min).
export default function ServerWaking() {
  const [waking, setWaking] = useState(false);
  useEffect(() => onWaking(setWaking), []);
  if (!waking) return null;
  return (
    <div role="status" className="card" style={{ position: "fixed", inset: "auto 16px 16px auto", maxWidth: 360, zIndex: 10 }}>
      <strong>Budimo server…</strong>
      <div className="muted">Prvo učitavanje može trajati do jednog minuta.</div>
    </div>
  );
}
