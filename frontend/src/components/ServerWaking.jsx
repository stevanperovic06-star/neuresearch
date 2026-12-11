import { Suspense, lazy, useEffect, useState } from "react";
import { onWaking } from "../api.js";

const Neuron3D = lazy(() => import("../three/Neuron3D.jsx"));

// Prikazuje se kad prvi zahtjev traje duže od 3 s.
export default function ServerWaking() {
  const [waking, setWaking] = useState(false);
  useEffect(() => onWaking(setWaking), []);
  if (!waking) return null;
  return (
    <div role="status" className="card waking">
      <Suspense fallback={<div className="pulse" aria-hidden="true" />}>
        <Neuron3D small />
      </Suspense>
      <div><strong>Budimo server…</strong><div className="muted small">Prvo učitavanje može trajati do jednog minuta.</div></div>
    </div>
  );
}
