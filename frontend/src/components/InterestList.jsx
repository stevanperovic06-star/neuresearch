import { Link } from "react-router-dom";
import { TrendingUp, TrendingDown, Minus } from "lucide-react";
import Sparkline from "./Sparkline.jsx";
import CountUp from "./anim/CountUp.jsx";

export const INTEREST_SOURCE = "Prema broju pregleda članaka na Wikipediji (engleski jezik), posljednjih 30 dana. Pokazuje interesovanje javnosti, ne učestalost bolesti.";

function Trend({ pct }) {
  if (pct === null || pct === undefined) return <span className="muted small">nema poređenja</span>;
  const Icon = pct > 0 ? TrendingUp : pct < 0 ? TrendingDown : Minus;
  return <span className={pct >= 0 ? "trend-up" : "trend-down"}><Icon size={16} strokeWidth={2} aria-hidden="true" /> {pct > 0 ? "+" : ""}{pct}%</span>;
}

export default function InterestList({ items }) {
  if (!items?.length) return <p className="muted">Podaci o interesovanju trenutno nisu dostupni.</p>;
  return (
    <>
      <ol className="grid" style={{ listStyle: "none", padding: 0, margin: 0 }}>
        {items.map((it, i) => (
          <li key={it.slug}>
            <Link to={`/pretraga?bolest=${it.slug}`} className="card" style={{ display: "flex", gap: 16, alignItems: "center", textDecoration: "none", color: "inherit", padding: "12px 24px" }}>
              <span className="muted" style={{ width: 24 }}>{i + 1}.</span>
              <span style={{ flex: 1 }}>{it.name_me}</span>
              <Sparkline values={it.history} />
              <span style={{ minWidth: 76, textAlign: "right" }}><CountUp value={it.views_30d} /></span>
              <Trend pct={it.trend_percent} />
            </Link>
          </li>
        ))}
      </ol>
      <p className="muted small" style={{ marginTop: 12 }}>{INTEREST_SOURCE}</p>
    </>
  );
}
