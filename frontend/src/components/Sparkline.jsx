// Mali grafikon trenda (SVG, bez biblioteke).
export default function Sparkline({ values, width = 90, height = 28 }) {
  if (!values || values.length < 2) return null;
  const max = Math.max(...values), min = Math.min(...values), span = max - min || 1;
  const pts = values.map((v, i) => `${(i / (values.length - 1)) * width},${height - 3 - ((v - min) / span) * (height - 6)}`).join(" ");
  return <svg className="sparkline" width={width} height={height} aria-hidden="true"><polyline points={pts} fill="none" stroke="var(--cyan)" strokeWidth="2" /></svg>;
}
