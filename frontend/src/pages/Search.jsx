import { useEffect, useMemo, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { ArrowLeft, ArrowRight, Check } from "lucide-react";
import { api } from "../api.js";
import Icon from "../components/Icon.jsx";
import { ROLES, AREAS, INTERESTS, CATEGORIES, PHASES, START, NOVELTY, SOURCE_TYPES, COUNTRIES } from "../data/text.js";
import NeuroLoader, { NeuroTransition } from "../components/anim/NeuroLoader.jsx";

const ALL_CATS = CATEGORIES.map((c) => c.id);
const norm = (s) => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/g, "d");
const toggle = (arr, v) => (arr.includes(v) ? arr.filter((x) => x !== v) : [...arr, v]);

export default function Search() {
  const nav = useNavigate();
  const [params] = useSearchParams();
  const [step, setStep] = useState(1);
  const [groups, setGroups] = useState(null);
  const [err, setErr] = useState(false);
  const [f, setF] = useState({ role: "", disease: "", diseaseName: "", subtype: "", sex: "", age: "", area: "", country: "",
    interests: INTERESTS.map((i) => i.id), categories: ALL_CATS, phases: [], start: "", novelty: "", sourceTypes: [], keywords: "" });
  const [subtypes, setSubtypes] = useState([]);
  const [q, setQ] = useState("");
  const set = (patch) => setF((p) => ({ ...p, ...patch }));

  useEffect(() => { api("/api/diseases").then(setGroups).catch(() => setErr(true)); }, []);
  useEffect(() => {   // bolest iz linka (npr. sa početne)
    const slug = params.get("bolest");
    if (slug && groups) {
      const d = groups.flatMap((g) => g.diseases).find((x) => x.slug === slug);
      if (d) set({ disease: d.slug, diseaseName: d.name_me });
    }
  }, [groups, params]);
  useEffect(() => {
    if (!f.disease) { setSubtypes([]); return; }
    api(`/api/diseases/${f.disease}`).then((d) => setSubtypes(d.subtypes || [])).catch(() => setSubtypes([]));
  }, [f.disease]);

  const filtered = useMemo(() => {
    if (!groups) return [];
    const n = norm(q);
    return groups.map((g) => ({ ...g, diseases: g.diseases.filter((d) => !n || norm(d.name_me).includes(n)) })).filter((g) => g.diseases.length);
  }, [groups, q]);

  const proStyle = f.role === "doctor" || f.role === "student";
  const canNext = step === 1 ? f.role && f.disease : step === 2 ? true : f.interests.length > 0;
  const countryList = f.area === "region" ? COUNTRIES.region : f.area === "europe" ? [...COUNTRIES.region, ...COUNTRIES.europe] : [];

  function submit() {
    const profile = { role: f.role, disease: f.disease, interests: f.interests, categories: f.categories };
    if (f.subtype) profile.subtype = f.subtype;
    if (f.sex) profile.sex = f.sex;
    if (f.age !== "") profile.age = Number(f.age);
    if (f.area) profile.area = f.area;
    if (f.country) profile.country = f.country;
    if (f.phases.length) profile.phases = f.phases;
    if (f.start) profile.start = f.start;
    if (f.novelty) profile.novelty = f.novelty;
    if (f.keywords.trim()) profile.keywords = f.keywords.trim();
    if (f.sourceTypes.length) profile.source_types = f.sourceTypes;
    // filteri ostaju samo u istoriji pregledača (ne šalju se nigdje osim u ovaj jedan zahtjev)
    nav("/rezultati", { state: { profile, label: f.diseaseName } });
  }

  const roleLabel = ROLES.find((r) => r.id === f.role)?.label;
  return (
    <div className="container">
      <h1 style={{ fontSize: "2.2rem" }}>Pretraga</h1>
      <div role="progressbar" aria-valuemin={1} aria-valuemax={3} aria-valuenow={step} aria-label={`Korak ${step} od 3`}>
        <div className="muted small">Korak {step}/3</div>
        <div className="progress"><div style={{ width: `${(step / 3) * 100}%` }} /></div>
      </div>

      <NeuroTransition trigger={step} />
      {step === 1 && (
        <div className="card">
          <h2>Vaša uloga i bolest koja vas zanima</h2>
          <div className="field">
            <span className="label">Informacije tražim kao</span>
            <div className="grid grid-2">
              {ROLES.map((r) => <button key={r.id} type="button" className="choice" aria-pressed={f.role === r.id} onClick={() => set({ role: r.id })}>{f.role === r.id && <Check size={20} aria-hidden="true" />}{r.label}</button>)}
            </div>
          </div>
          <div className="field">
            <label htmlFor="disease-q">Za koju bolest tražite informacije?</label>
            {f.disease && <p>Izabrano: <strong>{f.diseaseName}</strong> <button className="linkbtn" onClick={() => set({ disease: "", diseaseName: "", subtype: "" })}>promijeni</button></p>}
            {!f.disease && (
              <>
                <input id="disease-q" className="input" placeholder="Počnite da kucate naziv bolesti" value={q} onChange={(e) => setQ(e.target.value)} />
                {err && <p className="muted">Spisak bolesti trenutno nije dostupan. Pokušajte ponovo za nekoliko minuta.</p>}
                {!groups && !err && <NeuroLoader label="Učitavanje…" size={70} />}
                <div className="list-box" role="listbox" aria-label="Bolesti">
                  {filtered.map((g) => (
                    <div key={g.category}>
                      <h4>{g.category}</h4>
                      {g.diseases.map((d) => <button key={d.slug} role="option" onClick={() => { set({ disease: d.slug, diseaseName: d.name_me, subtype: "" }); setQ(""); }}>{d.name_me}</button>)}
                    </div>
                  ))}
                  {groups && !filtered.length && <p className="muted" style={{ padding: 16 }}>Nema bolesti sa tim nazivom.</p>}
                </div>
              </>
            )}
          </div>
          {subtypes.length > 0 && (
            <div className="field">
              <label htmlFor="subtype">Oblik bolesti (nije obavezno)</label>
              <select id="subtype" className="input" value={f.subtype} onChange={(e) => set({ subtype: e.target.value })}>
                <option value="">Svi oblici</option>
                {subtypes.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
          )}
        </div>
      )}

      {step === 2 && (
        <div className="card">
          <h2>Podaci za uslove učešća</h2>
          <p className="muted">Nije obavezno. Ako unesete starost i pol, preciznije provjeravamo uslove studija. Ništa se ne čuva.</p>
          <div className="field">
            <span className="label">Pol</span>
            <div className="grid grid-3">
              {[["male", "Muški"], ["female", "Ženski"]].map(([id, l]) => <button key={id} type="button" className="choice" aria-pressed={f.sex === id} onClick={() => set({ sex: f.sex === id ? "" : id })}>{l}</button>)}
            </div>
          </div>
          <div className="field">
            <label htmlFor="age">Starost (0–110)</label>
            <input id="age" className="input" type="number" min="0" max="110" inputMode="numeric" value={f.age} onChange={(e) => set({ age: e.target.value === "" ? "" : Math.min(110, Math.max(0, Number(e.target.value))) })} />
          </div>
          <div className="field">
            <span className="label">Područje</span>
            <div className="grid grid-2">
              {AREAS.map((a) => <button key={a.id} type="button" className="choice" aria-pressed={f.area === a.id} onClick={() => set({ area: f.area === a.id ? "" : a.id, country: "" })}>{a.label}</button>)}
            </div>
          </div>
          {countryList.length > 0 && (
            <div className="field">
              <label htmlFor="country">Država (nije obavezno)</label>
              <select id="country" className="input" value={f.country} onChange={(e) => set({ country: e.target.value })}>
                <option value="">Sve države u izabranom području</option>
                {countryList.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </select>
            </div>
          )}
        </div>
      )}

      {step === 3 && (
        <div className="card">
          <h2>Šta vas zanima?</h2>
          <p className="muted">Izaberite bar jedno.</p>
          <div className="grid grid-2 field">
            {INTERESTS.map((i) => (
              <button key={i.id} type="button" className="choice" aria-pressed={f.interests.includes(i.id)} onClick={() => set({ interests: toggle(f.interests, i.id) })}>
                <span>{f.interests.includes(i.id) && <Check size={18} aria-hidden="true" />}<strong>{i.label}</strong><span className="hint">{i.hint}</span></span>
              </button>
            ))}
          </div>
          <h2>Kakvo liječenje?</h2>
          <p className="muted">Može više; podrazumijevano je izabrano sve.</p>
          <div className="grid grid-2 field">
            {CATEGORIES.map((c) => (
              <button key={c.id} type="button" className="choice" aria-pressed={f.categories.includes(c.id)} onClick={() => set({ categories: toggle(f.categories, c.id) })}>
                <Icon name={c.icon} /><span><strong>{c.label}</strong><span className="hint">{c.hint}</span></span>
              </button>
            ))}
          </div>
          <details open={proStyle} className="field">
            <summary>Više opcija</summary>
            <div style={{ marginTop: 16 }}>
              <div className="field"><label className="label" htmlFor="kw">Ključne riječi (nije obavezno)</label>
                <input id="kw" className="input" type="text" maxLength={100} value={f.keywords} onChange={(e) => set({ keywords: e.target.value })}
                  placeholder="npr. genska terapija, ketogena ishrana, naziv lijeka" />
                <span className="hint">Prikazaće se samo stavke koje sadrže sve unesene riječi. Tekstovi su većinom na engleskom, pa nazivi lijekova i stručni izrazi na engleskom daju najbolje rezultate.</span></div>
              <div className="field"><span className="label">Koliko je ispitivanje odmaklo</span>
                {PHASES.map((p) => <label key={p.id} style={{ display: "block" }}><input type="checkbox" checked={f.phases.includes(p.id)} onChange={() => set({ phases: toggle(f.phases, p.id) })} /> {p.label} <span className="muted small">({p.tech})</span></label>)}</div>
              <div className="field"><span className="label">Kada počinje</span>
                {START.map((s) => <label key={s.id} style={{ display: "block" }}><input type="radio" name="start" checked={f.start === s.id} onChange={() => set({ start: s.id })} /> {s.label}</label>)}
                {f.start && <button className="linkbtn" onClick={() => set({ start: "" })}>ukloni izbor</button>}</div>
              <div className="field"><span className="label">Koliko je novo</span>
                {NOVELTY.map((s) => <label key={s.id} style={{ display: "block" }}><input type="radio" name="novelty" checked={f.novelty === s.id} onChange={() => set({ novelty: s.id })} /> {s.label}</label>)}
                {f.novelty && <button className="linkbtn" onClick={() => set({ novelty: "" })}>ukloni izbor</button>}</div>
              <div className="field"><span className="label">Vrsta izvora (za saznanja)</span>
                {SOURCE_TYPES.map((s) => <label key={s.id} style={{ display: "block" }}><input type="checkbox" checked={f.sourceTypes.includes(s.id)} onChange={() => set({ sourceTypes: toggle(f.sourceTypes, s.id) })} /> {s.label} {s.tech && <span className="muted small">({s.tech})</span>}</label>)}</div>
            </div>
          </details>
          <div className="card" style={{ background: "rgba(255,255,255,0.03)" }}>
            <h3>Sažetak izabranog</h3>
            <ul style={{ margin: 0, paddingLeft: 20 }}>
              <li>Uloga: {roleLabel}</li>
              <li>Bolest: {f.diseaseName}{f.subtype ? ` (${f.subtype})` : ""}</li>
              <li>Pol: {f.sex ? (f.sex === "male" ? "muški" : "ženski") : "nije uneseno"}; starost: {f.age !== "" ? f.age : "nije unesena"}</li>
              <li>Područje: {AREAS.find((a) => a.id === f.area)?.label || "nije izabrano"}{f.country ? `, ${countryList.find(([v]) => v === f.country)?.[1]}` : ""}</li>
              <li>Zanima vas: {f.interests.map((i) => INTERESTS.find((x) => x.id === i)?.label).join(", ") || "nije izabrano"}</li>
              <li>Liječenje: {f.categories.length === ALL_CATS.length ? "sve vrste" : f.categories.map((c) => CATEGORIES.find((x) => x.id === c)?.label).join(", ") || "nije izabrano"}</li>
            </ul>
          </div>
        </div>
      )}

      <div style={{ display: "flex", justifyContent: "space-between", marginTop: 24, gap: 16 }}>
        <button className="btn" disabled={step === 1} onClick={() => setStep(step - 1)}><ArrowLeft size={18} aria-hidden="true" /> Nazad</button>
        {step < 3
          ? <button className="btn btn-primary" disabled={!canNext} onClick={() => setStep(step + 1)}>Dalje <ArrowRight size={18} aria-hidden="true" /></button>
          : <button className="btn btn-primary" disabled={!canNext || (f.categories.length === 0)} onClick={submit}>Prikaži rezultate <ArrowRight size={18} aria-hidden="true" /></button>}
      </div>
    </div>
  );
}
