import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Bar } from "react-chartjs-2";
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Tooltip } from "chart.js";
import { api } from "../api.js";
import CountUp from "../components/anim/CountUp.jsx";
import Reveal from "../components/anim/Reveal.jsx";
import { INTEREST_SOURCE } from "../components/InterestList.jsx";
import Sparkline from "../components/Sparkline.jsx";

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip);
ChartJS.defaults.color = "#A9B4C8";
ChartJS.defaults.borderColor = "rgba(255,255,255,0.08)";

function Chart({ title, entries, horizontal = false }) {
  if (!entries.length) return null;
  const data = { labels: entries.map((e) => e[0]), datasets: [{ data: entries.map((e) => e[1]), backgroundColor: "rgba(139,124,255,0.75)", borderRadius: 6 }] };
  return (
    <Reveal className="card">
      <h3>{title}</h3>
      <div className="chart-box"><Bar data={data} options={{ indexAxis: horizontal ? "y" : "x", maintainAspectRatio: false, plugins: { legend: { display: false } } }} /></div>
    </Reveal>
  );
}

export default function Disease() {
  const { slug } = useParams();
  const [d, setD] = useState(null);
  const [stats, setStats] = useState(null);
  const [err, setErr] = useState(false);
  useEffect(() => {
    setD(null); setStats(null); setErr(false);
    api(`/api/diseases/${slug}`).then(setD).catch(() => setErr(true));
    api(`/api/stats/${slug}`).then(setStats).catch(() => {});
  }, [slug]);
  if (err) return <div className="container"><p>Bolest nije pronađena ili podaci trenutno nisu dostupni.</p><Link to="/bolesti">Nazad na bolesti</Link></div>;
  if (!d) return <div className="container muted">Učitavanje…</div>;
  const pi = d.public_interest;
  const trend = pi && pi.views_prev_30d ? Math.round(((pi.views_30d - pi.views_prev_30d) * 100) / pi.views_prev_30d) : null;
  return (
    <div className="container">
      <h1 style={{ fontSize: "2.4rem" }}>{d.name_me}</h1>
      <p className="muted">{d.category_me}</p>
      {d.description_me && <p>{d.description_me}</p>}
      <p><Link to={`/pretraga?bolest=${d.slug}`} className="btn btn-primary">Pronađi informacije za ovu bolest</Link></p>
      <div className="grid grid-3 section">
        <div className="card"><div className="step-num"><CountUp value={d.active_studies} /></div>studija prima učesnike</div>
        <div className="card"><div className="step-num"><CountUp value={d.articles} /></div>novih naučnih radova</div>
        {pi && <div className="card"><div className="step-num"><CountUp value={pi.views_30d} /></div>pregleda članka u 30 dana{trend !== null && <> ({trend > 0 ? "+" : ""}{trend}%)</>}</div>}
      </div>
      {stats && (
        <section className="section grid grid-2">
          <Chart title="Studije po godini početka" entries={Object.entries(stats.by_year)} />
          <Chart title="Studije po fazama" entries={Object.entries(stats.by_phase)} />
          <Chart title="Studije po vrsti liječenja" entries={Object.entries(stats.by_category)} horizontal />
          <Chart title="Države sa najviše studija (prvih 10)" entries={stats.by_country} horizontal />
        </section>
      )}
      {stats?.top_terms?.length > 0 && (
        <Reveal as="section" className="section">
          <h2>Najčešći pojmovi u radovima</h2>
          <p>{stats.top_terms.slice(0, 30).map(([t, c]) => <span className="badge" key={t}>{t} ({c})</span>)}</p>
        </Reveal>
      )}
      {pi && <section className="section"><h2>Interesovanje javnosti</h2><p className="muted small">{INTEREST_SOURCE}</p></section>}
      {d.latest_articles.length > 0 && (
        <section className="section">
          <h2>Najnoviji radovi</h2>
          {d.latest_articles.map((a) => <p key={a.pmid}><a href={a.url} target="_blank" rel="noreferrer">{a.title}</a>{a.machine_translated && <span className="muted small"> (mašinski prevod)</span>}</p>)}
        </section>
      )}
    </div>
  );
}
