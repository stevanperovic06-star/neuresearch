import { motion, useMotionValue, useSpring, useReducedMotion } from "motion/react";

// Dugme blago prati kursor (najviše 10 px); na telefonu i uz smanjeno kretanje miruje.
export default function MagneticButton({ children }) {
  const reduce = useReducedMotion();
  const x = useSpring(useMotionValue(0), { stiffness: 200, damping: 18 });
  const y = useSpring(useMotionValue(0), { stiffness: 200, damping: 18 });
  const fine = typeof window !== "undefined" && window.matchMedia?.("(hover: hover) and (pointer: fine)").matches;
  if (reduce || !fine) return <div style={{ display: "inline-block" }}>{children}</div>;
  return (
    <motion.div style={{ x, y, display: "inline-block" }}
      onPointerMove={(e) => {
        const r = e.currentTarget.getBoundingClientRect();
        x.set(((e.clientX - r.left) / r.width - 0.5) * 20);
        y.set(((e.clientY - r.top) / r.height - 0.5) * 14);
      }}
      onPointerLeave={() => { x.set(0); y.set(0); }}>
      {children}
    </motion.div>
  );
}
