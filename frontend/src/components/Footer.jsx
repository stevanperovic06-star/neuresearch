import { useEffect, useState } from "react";
import { api } from "../api.js";
import { DISCLAIMER } from "../data/text.js";

const THREE_DAYS = 3 * 24 * 3600 * 1000;

export default function Footer() {
  const [status, setStatus] = useState(null);
  useEffect(() => { api("/api/status").then(setStatus).catch(() => setStatus({ last_success: null })); }, []);
  const last = status?.last_success ? new Date(status.last_success + "Z") : null;
  const stale = last && Date.now() - last.getTime() > THREE_DAYS;
  return (
    <footer className="footer">
      <p>Podaci: ClinicalTrials.gov, PubMed i Evropska agencija za lijekove. Posljednje ažuriranje: {last ? last.toLocaleDateString("sr-Latn-ME") : "nije dostupno"}.</p>
      {stale && <p>Podaci možda nisu najnoviji.</p>}
      <p>{DISCLAIMER}</p>
    </footer>
  );
}
