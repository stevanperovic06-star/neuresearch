import { useEffect, useRef } from "react";
import { motion, useMotionValue, useSpring, useTransform, useReducedMotion } from "motion/react";

// Naslov: slova se pojavljuju jedno po jedno (iz zamućenja u oštro); na desktopu slovo koje je bliže mišu
// postaje deblje (wght), veće i dobija cijan sjaj. Sve ide kroz motion vrijednosti, bez React re-rendera pri pokretu miša.
const MAX_INTRO = 0.5;   // cijela uvodna animacija najviše ~0.5 s (sadržaj se ne krije duže od 0.8 s)

function Letter({ ch, index, step, mouse, canHover, className }) {
  const ref = useRef(null);
  const center = useRef({ x: 0, y: 0 });
  const raw = useTransform([mouse.x, mouse.y], ([mx, my]) => {
    if (!canHover || mx === null) return 0;
    const d = Math.hypot(mx - center.current.x, my - center.current.y);
    return Math.max(0, 1 - d / 140);
  });
  const p = useSpring(raw, { stiffness: 220, damping: 22 });
  const weight = useTransform(p, (v) => `"wght" ${Math.round(400 + v * 300)}`);   // Space Grotesk ima osu do 700
  const scale = useTransform(p, [0, 1], [1, 1.12]);
  const glow = useTransform(p, (v) => `0 0 ${Math.round(v * 22)}px rgba(79, 209, 255, ${v * 0.9})`);

  useEffect(() => {
    const measure = () => {
      const r = ref.current?.getBoundingClientRect();
      if (r) center.current = { x: r.left + r.width / 2, y: r.top + r.height / 2 };
    };
    measure();
    window.addEventListener("resize", measure);
    window.addEventListener("scroll", measure, { passive: true });
    return () => { window.removeEventListener("resize", measure); window.removeEventListener("scroll", measure); };
  }, []);

  return (
    <motion.span ref={ref} aria-hidden="true" className={className}
      initial={{ opacity: 0, filter: "blur(8px)" }} animate={{ opacity: 1, filter: "blur(0px)" }}
      transition={{ delay: index * step, duration: 0.3 }}
      style={{ display: "inline-block", fontVariationSettings: weight, scale, textShadow: glow, whiteSpace: "pre" }}>
      {ch}
    </motion.span>
  );
}

// parts: [{ text, className }]
export default function NeuroTitle({ parts, as: Tag = "h1", className = "" }) {
  const reduce = useReducedMotion();
  const mx = useMotionValue(null), my = useMotionValue(null);
  const canHover = typeof window !== "undefined" && window.matchMedia?.("(hover: hover) and (pointer: fine)").matches;
  const label = parts.map((p) => p.text).join("");
  const total = label.length;
  const step = Math.min(0.03, MAX_INTRO / total);

  if (reduce) {
    return <Tag className={className} aria-label={label}>{parts.map((p, i) => <span key={i} className={p.className}>{p.text}</span>)}</Tag>;
  }
  let idx = 0;
  return (
    <Tag className={className} aria-label={label}
      onPointerMove={canHover ? (e) => { mx.set(e.clientX); my.set(e.clientY); } : undefined}
      onPointerLeave={canHover ? () => { mx.set(null); my.set(null); } : undefined}>
      {parts.map((part, pi) => [...part.text].map((ch) => (
        <Letter key={`${pi}-${idx}`} ch={ch} index={idx++} step={step} mouse={{ x: mx, y: my }} canHover={canHover} className={part.className} />
      )))}
    </Tag>
  );
}
