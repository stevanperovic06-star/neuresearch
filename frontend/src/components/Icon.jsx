import { Pill, FlaskConical, Dna, Zap, Stethoscope, Dumbbell, Smartphone, Apple } from "lucide-react";

const MAP = { Pill, FlaskConical, Dna, Zap, Stethoscope, Dumbbell, Smartphone, Apple };
export default function Icon({ name, size = 24 }) {
  const C = MAP[name] || Pill;
  return <C size={size} strokeWidth={1.75} aria-hidden="true" />;
}
