import { motion, useReducedMotion } from "motion/react";

// Tekst se otkriva riječ po riječ (ukupno najviše ~0.6 s).
export default function RevealWords({ text, className = "" }) {
  const reduce = useReducedMotion();
  const words = text.split(" ");
  if (reduce) return <p className={className}>{text}</p>;
  const step = Math.min(0.08, 0.6 / words.length);
  return (
    <p className={className} aria-label={text}>
      {words.map((w, i) => (
        <motion.span key={i} aria-hidden="true" style={{ display: "inline-block", marginRight: "0.28em" }}
          initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 + i * step, duration: 0.3 }}>
          {w}
        </motion.span>
      ))}
    </p>
  );
}
