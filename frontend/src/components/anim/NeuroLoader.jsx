import { useEffect, useRef, useState } from "react";
import { useReducedMotion } from "motion/react";

// Sopstveni crtež: profil glave, mozak i živac niz koji impulsi putuju dolje pa nazad.
const HEAD = "M70 252 C72 222 70 206 62 196 C48 198 36 196 36 184 C36 178 39 175 37 172 C34 169 35 166 38 163 C34 160 32 156 37 153 L22 149 C18 147 19 143 23 139 C30 129 33 120 32 110 C24 58 60 16 112 16 C164 16 194 52 190 104 C188 134 172 150 164 170 C158 188 164 214 184 232 C194 240 200 246 202 252";
const BRAIN = "M50 98 C44 78 58 60 74 60 C78 44 100 36 114 44 C128 34 154 40 158 56 C174 58 182 76 176 90 C186 104 174 122 160 120 C154 134 134 136 126 126 C112 136 92 132 88 120 C72 126 56 118 58 108 C52 108 50 104 50 98 Z";
const FOLDS = [
  "M66 92 C74 80 84 90 94 82 C102 74 92 66 102 58", "M108 98 C114 86 130 96 136 82 C142 70 128 66 136 54",
  "M76 112 C88 104 96 114 106 108", "M144 104 C154 94 162 104 170 96", "M118 118 C126 108 138 116 146 110",
];
const NERVE = "M106 92 C118 104 128 116 134 132 C142 152 122 174 126 198 C129 218 140 232 142 254";
const NODES = [[68, 82], [88, 64], [112, 54], [142, 58], [164, 80], [152, 108], [126, 90], [100, 96], [76, 106], [134, 118]];

export default function NeuroLoader({ label, size = 120 }) {
  const reduce = useReducedMotion();
  return (
    <div className="neuro-loader" role={label ? "status" : undefined}>
      <svg viewBox="0 0 220 260" width={size} height={size * 260 / 220} aria-hidden="true" className={reduce ? "" : "live"}>
        <path d={HEAD} className="nl-head" />
        <path d={BRAIN} className="nl-brain" />
        {FOLDS.map((d) => <path key={d} d={d} className="nl-fold" />)}
        <ellipse cx="156" cy="132" rx="17" ry="11" className="nl-brain" />
        <path d={NERVE} className="nl-nerve" />
        {NODES.map(([x, y], i) => <circle key={i} cx={x} cy={y} r="3.2" className="nl-node" style={{ animationDelay: `${(i * 0.13) % 1.2}s` }} />)}
        {!reduce && [0, 0.18, 0.36].map((delay) => (
          <circle key={delay} r={delay ? 3.2 : 5} className="nl-impulse">
            <animateMotion dur="1.6s" begin={`${delay}s`} repeatCount="indefinite" path={NERVE}
              keyPoints="0;1;0" keyTimes="0;0.5;1" calcMode="linear" />
          </circle>
        ))}
      </svg>
      {label && <span className="muted">{label}</span>}
    </div>
  );
}

// Glava za „Kako radi“: svaki korak priče ističe drugi dio crteža.
const LINKS = "M68 82 L88 64 L112 54 L142 58 L164 80 L152 108 L126 90 L100 96 L76 106 L68 82 M88 64 L100 96 L112 54 L126 90 L142 58 M126 90 L134 118 L152 108";
const CAPTIONS = ["Činjenice ulaze", "Pravila u bazi znanja", "Zaključivanje povezuje", "Objašnjenje izlazi"];

export function NeuroHead({ stage }) {
  const reduce = useReducedMotion();
  const flow = stage === 0 ? "1;0" : "0;1";   // prvi korak: impulsi ulaze (naviše); posljednji: izlaze (naniže)
  return (
    <div className={`neuro-loader neuro-head stage-${stage}`}>
      <svg viewBox="0 0 220 260" className={reduce ? "" : "live"} aria-hidden="true">
        <path d={HEAD} className="nl-head" />
        <path d={BRAIN} className="nl-brain" />
        {FOLDS.map((d) => <path key={d} d={d} className="nl-fold" />)}
        <ellipse cx="156" cy="132" rx="17" ry="11" className="nl-brain" />
        <path d={NERVE} className="nl-nerve" />
        <path d={LINKS} className="nl-links" />
        {NODES.map(([x, y], i) => <circle key={i} cx={x} cy={y} r="3.2" className="nl-node" style={{ animationDelay: `${(i * 0.13) % 1.2}s` }} />)}
        {!reduce && (stage === 0 || stage === 3) && [0, 0.5, 1].map((delay) => (
          <circle key={`${stage}-${delay}`} r="4.5" className="nl-impulse" opacity="0">
            <set attributeName="opacity" to="1" begin={`${delay}s`} />
            <animateMotion dur="1.5s" begin={`${delay}s`} repeatCount="indefinite" path={NERVE} keyPoints={flow} keyTimes="0;1" calcMode="linear" />
          </circle>
        ))}
      </svg>
      <span className="muted">{CAPTIONS[stage]}</span>
    </div>
  );
}

// Kratki prelaz (0,6 s) kad se promijeni ekran ili korak pretrage; ne blokira klikove.
export function NeuroTransition({ trigger }) {
  const reduce = useReducedMotion();
  const last = useRef(trigger);
  const [on, setOn] = useState(false);
  useEffect(() => {
    if (last.current === trigger) return;   // prvo učitavanje nije prelaz
    last.current = trigger;
    setOn(true);
    const t = setTimeout(() => setOn(false), 600);
    return () => clearTimeout(t);
  }, [trigger]);
  if (!on || reduce) return null;
  return <div className="neuro-transition" aria-hidden="true"><NeuroLoader size={150} /></div>;
}
