import { motion, useReducedMotion } from "motion/react";

// Sekcija se pojavljuje pri skrolu (jednom).
export default function Reveal({ children, className = "", as = "div" }) {
  const reduce = useReducedMotion();
  const Tag = motion[as];
  if (reduce) return <Tag className={className}>{children}</Tag>;
  return (
    <Tag className={className} initial={{ opacity: 0, y: 16 }} whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-40px" }} transition={{ duration: 0.4 }}>
      {children}
    </Tag>
  );
}
