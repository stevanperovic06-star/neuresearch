import { useEffect, useState } from "react";
import { api } from "../api.js";

export default function Home() {
  const [status, setStatus] = useState(null);
  const [error, setError] = useState(false);
  useEffect(() => { api("/api/status").then(setStatus).catch(() => setError(true)); }, []);
  return (
    <main className="container">
      <h1 className="logo"><span>Neu</span><b>Re</b><b>Search</b></h1>
      <p>Svako neurološko istraživanje, na jednom mjestu</p>
      {error && <p className="muted">Podaci trenutno nisu dostupni. Pokušajte ponovo za nekoliko minuta.</p>}
      {status && <p className="muted">Izvora sa podacima: {status.length}</p>}
    </main>
  );
}
