import { useMemo, useRef } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { OrbitControls, Html } from "@react-three/drei";
import { EffectComposer, Bloom } from "@react-three/postprocessing";
import { useReducedMotion } from "motion/react";
import * as THREE from "three";
import { hasWebGL } from "./webgl.js";

// 3D neuron: soma (sfera deformisana šumom, pulsira), dendriti (TubeGeometry po CatmullRomCurve3, 1-2 nivoa grananja),
// akson sa mijelinskim omotačem (kapsule sa razmacima = Ranvijeovi čvorovi), akcioni potencijal koji „skače" sa čvora
// na čvor svakih ~2.5 s i sinapsa sa česticama. `focus`: dendrites | soma | axon | synapse (za skrol priču).
const PERIOD = 2.5;
const AXON_START = 1.05, AXON_END = 7.4, SEGMENTS = 6;
const DIM = "#3a3566", BRIGHT = "#4FD1FF", BASE = "#8B7CFF";
function rng(seed) { let s = seed; return () => ((s = (s * 1664525 + 1013904223) % 4294967296) / 4294967296); }
const tone = (on, focus) => (focus == null || on ? (focus == null ? BASE : BRIGHT) : DIM);

function Soma({ focus }) {
  const ref = useRef();
  const geo = useMemo(() => {
    const g = new THREE.IcosahedronGeometry(1, 4);
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      const k = 1 + 0.12 * Math.sin(3 * x + 1) * Math.sin(3 * y + 2) * Math.sin(3 * z + 3);
      p.setXYZ(i, x * k, y * k, z * k);
    }
    g.computeVertexNormals();
    return g;
  }, []);
  useFrame((s) => { ref.current.scale.setScalar(1 + Math.sin(s.clock.elapsedTime * 2) * 0.04); });
  return <mesh ref={ref} geometry={geo}><meshBasicMaterial color={tone(focus === "soma", focus)} toneMapped={false} /></mesh>;
}

function Dendrites({ focus }) {
  const geos = useMemo(() => {
    const r = rng(11), out = [];
    const n = 7;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2, el = (r() - 0.5) * 1.6;
      const dir = new THREE.Vector3(-0.35 - r() * 0.65, Math.sin(el) + Math.cos(a) * 0.6, Math.sin(a)).normalize();
      const pts = [0.9, 1.7, 2.5, 3.2].map((d, k) => dir.clone().multiplyScalar(d).add(new THREE.Vector3((r() - 0.5) * 0.5 * k, (r() - 0.5) * 0.5 * k, (r() - 0.5) * 0.5 * k)));
      out.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.06, 6));
      const levels = 1 + (i % 2);
      for (let b = 0; b < levels + 1; b++) {   // 1-2 nivoa grananja
        const from = pts[1 + (b % 2)], d2 = dir.clone().add(new THREE.Vector3(r() - 0.5, r() - 0.5, r() - 0.5).multiplyScalar(1.1)).normalize();
        const bp = [from, from.clone().addScaledVector(d2, 0.8), from.clone().addScaledVector(d2, 1.5).add(new THREE.Vector3(0, (r() - 0.5) * 0.4, 0))];
        out.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(bp), 16, 0.035, 5));
      }
    }
    return out;
  }, []);
  const c = tone(focus === "dendrites", focus);
  return <group>{geos.map((g, i) => <mesh key={i} geometry={g}><meshBasicMaterial color={c} toneMapped={false} /></mesh>)}</group>;
}

function Axon({ focus, nodes }) {
  const c = tone(focus === "axon", focus);
  const segLen = (AXON_END - AXON_START) / SEGMENTS;
  return (
    <group>
      <mesh position={[(AXON_START + AXON_END) / 2, 0, 0]} rotation={[0, 0, Math.PI / 2]}>
        <cylinderGeometry args={[0.07, 0.07, AXON_END - AXON_START, 8]} /><meshBasicMaterial color={c} toneMapped={false} />
      </mesh>
      {Array.from({ length: SEGMENTS }, (_, i) => (   // mijelinski omotač: kapsule sa razmacima između
        <mesh key={i} position={[AXON_START + segLen * (i + 0.5), 0, 0]} rotation={[0, 0, Math.PI / 2]}>
          <capsuleGeometry args={[0.2, segLen * 0.62, 4, 12]} />
          <meshBasicMaterial color={c} transparent opacity={0.55} toneMapped={false} />
        </mesh>
      ))}
    </group>
  );
}

function Synapse({ focus, burst }) {
  const pts = useRef(), N = 24;
  const seeds = useMemo(() => { const r = rng(5); return Array.from({ length: N }, () => new THREE.Vector3(0.6 + r() * 1.2, (r() - 0.5) * 1.6, (r() - 0.5) * 1.6)); }, []);
  const pos = useMemo(() => new Float32Array(N * 3), []);
  useFrame((s) => {
    const age = s.clock.elapsedTime - burst.current;
    const a = age >= 0 && age < 1.2 ? age / 1.2 : -1;
    seeds.forEach((v, i) => { if (a < 0) pos.set([0, 0, -50], i * 3); else pos.set([AXON_END + 0.5 + v.x * a, v.y * a, v.z * a], i * 3); });
    pts.current.geometry.attributes.position.needsUpdate = true;
    pts.current.material.opacity = a < 0 ? 0 : 1 - a;
  });
  const c = tone(focus === "synapse", focus);
  return (
    <group>
      <mesh position={[AXON_END + 0.3, 0, 0]}><sphereGeometry args={[0.33, 16, 16]} /><meshBasicMaterial color={c} toneMapped={false} /></mesh>
      <points ref={pts}><bufferGeometry><bufferAttribute attach="attributes-position" args={[pos, 3]} /></bufferGeometry>
        <pointsMaterial color="#4FD1FF" size={0.09} transparent toneMapped={false} /></points>
    </group>
  );
}

function ActionPotential({ stops, burst }) {
  const ref = useRef(), fired = useRef(false);
  useFrame((s) => {
    const phase = (s.clock.elapsedTime % PERIOD) / PERIOD;
    const span = stops.length - 1, f = Math.min(phase * 1.05, 1) * span;   // impuls stigne prije kraja perioda
    const i = Math.min(Math.floor(f), span - 1), local = f - i;
    const jump = Math.min(local / 0.35, 1), e = jump * jump * (3 - 2 * jump);   // skok sa čvora na čvor, pa zadržavanje
    ref.current.position.set(stops[i] + (stops[i + 1] - stops[i]) * e, 0, 0);
    if (phase > 0.9 && !fired.current) { burst.current = s.clock.elapsedTime; fired.current = true; }
    if (phase < 0.1) fired.current = false;
  });
  return <mesh ref={ref}><sphereGeometry args={[0.24, 16, 16]} /><meshBasicMaterial color="#9CE6FF" toneMapped={false} /></mesh>;
}

function Scene({ focus, labels, small }) {
  const burst = useRef(-10);
  const segLen = (AXON_END - AXON_START) / SEGMENTS;
  const stops = useMemo(() => [0.6, ...Array.from({ length: SEGMENTS }, (_, i) => AXON_START + segLen * (i + 1)).slice(0, -1), AXON_END], [segLen]);
  const lab = (text, pos, key) => labels && !small && <Html position={pos} center distanceFactor={9} style={{ pointerEvents: "none", color: focus === key ? "#4FD1FF" : "#A9B4C8", fontSize: "13px", whiteSpace: "nowrap" }}>{text}</Html>;
  return (
    <group position={[small ? -2.2 : -1.9, 0, 0]} scale={small ? 0.55 : 1}>
      <Soma focus={focus} /><Dendrites focus={focus} /><Axon focus={focus} /><Synapse focus={focus} burst={burst} />
      <ActionPotential stops={stops} burst={burst} />
      {lab("Dendriti", [-2.4, 1.9, 0], "dendrites")}{lab("Soma", [0, -1.5, 0], "soma")}
      {lab("Akson", [4, 0.9, 0], "axon")}{lab("Sinapsa", [AXON_END + 0.4, -1, 0], "synapse")}
    </group>
  );
}

export default function Neuron3D({ small = false, focus = null, labels = true }) {
  const reduce = useReducedMotion();
  if (reduce || !hasWebGL()) return <div className="pulse" aria-hidden="true" />;   // smanjeno kretanje: bez 3D
  const mobile = window.matchMedia("(max-width: 768px)").matches;
  return (
    <div aria-hidden="true" style={{ width: small ? 90 : "100%", height: small ? 60 : "100%", minHeight: small ? 60 : 240 }}>
      <Canvas dpr={[1, 1.5]} camera={{ position: [0, 2, small ? 20 : 18], fov: 45 }}>
        <Scene focus={focus} labels={labels} small={small} />
        {!small && <OrbitControls autoRotate autoRotateSpeed={0.8} enablePan={false} enableZoom={!mobile} />}
        {!small && <EffectComposer><Bloom intensity={0.9} luminanceThreshold={0.3} mipmapBlur /></EffectComposer>}
      </Canvas>
    </div>
  );
}
