import { useEffect, useMemo, useRef, useState } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { EffectComposer, Bloom } from "@react-three/postprocessing";
import { PerformanceMonitor } from "@react-three/drei";
import * as THREE from "three";
import { hasWebGL } from "./webgl.js";

// 3D mreža neurona: sve proceduralno (bez modela i tekstura). Dvije hemisfere (elipsoidi), veze sa 2-3 najbliža
// susjeda, svijetle tačke (impulsi) putuju po vezama, neuron zasvijetli kad impuls stigne. Klik pokreće talas.
function rng(seed) { let s = seed; return () => ((s = (s * 1664525 + 1013904223) % 4294967296) / 4294967296); }

function buildNetwork(n) {
  const rand = rng(7);
  const pts = [];
  while (pts.length < n) {                                  // dvije elipsoidne hemisfere
    const side = pts.length % 2 ? 1 : -1;
    const x = rand() * 2 - 1, y = rand() * 2 - 1, z = rand() * 2 - 1;
    if (x * x + y * y + z * z > 1) continue;
    pts.push(new THREE.Vector3(side * 0.85 + x * 1.35, y * 1.25, z * 1.7));
  }
  const edgeSet = new Set(), edges = [];
  pts.forEach((p, i) => {
    const near = pts.map((q, j) => [j, p.distanceToSquared(q)]).filter(([j]) => j !== i).sort((a, b) => a[1] - b[1]).slice(0, 2 + (i % 2));
    near.forEach(([j]) => { const k = i < j ? `${i}-${j}` : `${j}-${i}`; if (!edgeSet.has(k)) { edgeSet.add(k); edges.push([i, j]); } });
  });
  const adj = pts.map(() => []);
  edges.forEach(([a, b], e) => { adj[a].push(e); adj[b].push(e); });
  return { pts, edges, adj };
}

const VIOLET = new THREE.Color("#8B7CFF"), CYAN = new THREE.Color("#4FD1FF");

function Network({ count, running }) {
  const net = useMemo(() => buildNetwork(count), [count]);
  const { camera, gl } = useThree();
  const group = useRef(), mesh = useRef(), points = useRef();
  const mouse = useRef({ x: 0, y: 0 });
  const glow = useRef(new Float32Array(count));
  const pulses = useRef(Array.from({ length: 40 }, (_, i) => ({ e: (i * 7) % net.edges.length, t: (i % 10) / 10, dir: 1, speed: 0.35 + (i % 5) * 0.08 })));
  const waves = useRef([]);   // { hops: Int array, start }
  const dummy = useMemo(() => new THREE.Object3D(), []);
  const lineGeo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(net.edges.flatMap(([a, b]) => [...net.pts[a].toArray(), ...net.pts[b].toArray()])), 3));
    return g;
  }, [net]);
  const pulsePos = useMemo(() => new Float32Array(40 * 3), []);

  useEffect(() => {   // kamera blago prati miš; klik/dodir u hero-u pokreće talas
    const move = (e) => { mouse.current = { x: (e.clientX / window.innerWidth) * 2 - 1, y: -((e.clientY / window.innerHeight) * 2 - 1) }; };
    const down = (e) => {
      if (!e.target.closest?.(".hero")) return;
      const rect = gl.domElement.getBoundingClientRect();
      const nx = ((e.clientX - rect.left) / rect.width) * 2 - 1, ny = -(((e.clientY - rect.top) / rect.height) * 2 - 1);
      let best = 0, bd = Infinity;
      net.pts.forEach((p, i) => {
        const v = p.clone().applyMatrix4(group.current.matrixWorld).project(camera);
        const d = (v.x - nx) ** 2 + (v.y - ny) ** 2;
        if (d < bd) { bd = d; best = i; }
      });
      const hops = new Array(net.pts.length).fill(-1); hops[best] = 0;     // BFS po vezama
      const queue = [best];
      while (queue.length) {
        const c = queue.shift();
        net.adj[c].forEach((e) => { const o = net.edges[e][0] === c ? net.edges[e][1] : net.edges[e][0]; if (hops[o] < 0) { hops[o] = hops[c] + 1; queue.push(o); } });
      }
      waves.current.push({ hops, start: performance.now() / 1000 });
    };
    window.addEventListener("pointermove", move, { passive: true });
    window.addEventListener("pointerdown", down);
    return () => { window.removeEventListener("pointermove", move); window.removeEventListener("pointerdown", down); };
  }, [camera, gl, net]);

  useFrame((state, delta) => {
    if (!running) return;
    const g = group.current;
    g.rotation.y += delta * 0.06;
    camera.position.x += (mouse.current.x * 0.6 - camera.position.x) * 0.03;
    camera.position.y += (mouse.current.y * 0.4 - camera.position.y) * 0.03;
    camera.lookAt(0, 0, 0);
    const now = performance.now() / 1000;
    pulses.current.forEach((p, i) => {   // impulsi putuju po vezama
      p.t += delta * p.speed;
      if (p.t >= 1) {
        const target = p.dir > 0 ? net.edges[p.e][1] : net.edges[p.e][0];
        glow.current[target] = 1;
        const opts = net.adj[target];
        const e = opts[Math.floor(Math.random() * opts.length)];
        p.dir = net.edges[e][0] === target ? 1 : -1; p.e = e; p.t = 0;
      }
      const [a, b] = net.edges[p.e], from = p.dir > 0 ? a : b, to = p.dir > 0 ? b : a;
      new THREE.Vector3().lerpVectors(net.pts[from], net.pts[to], p.t).toArray(pulsePos, i * 3);
    });
    waves.current = waves.current.filter((w) => now - w.start < 6);
    waves.current.forEach((w) => w.hops.forEach((h, i) => { if (h >= 0 && Math.abs(now - w.start - h * 0.12) < 0.04) glow.current[i] = 1; }));
    for (let i = 0; i < count; i++) {
      glow.current[i] = Math.max(0, glow.current[i] - delta * 1.6);
      const c = VIOLET.clone().lerp(CYAN, glow.current[i]).multiplyScalar(0.55 + glow.current[i] * 2.2);   // >1 = svijetli u bloom-u
      mesh.current.setColorAt(i, c);
    }
    mesh.current.instanceColor.needsUpdate = true;
    points.current.geometry.attributes.position.needsUpdate = true;
  });

  useEffect(() => {
    net.pts.forEach((p, i) => { dummy.position.copy(p); dummy.updateMatrix(); mesh.current.setMatrixAt(i, dummy.matrix); });
    mesh.current.instanceMatrix.needsUpdate = true;
  }, [net, dummy]);

  return (
    <group ref={group}>
      <instancedMesh ref={mesh} args={[null, null, count]}>
        <sphereGeometry args={[0.055, 10, 10]} />
        <meshBasicMaterial toneMapped={false} />
      </instancedMesh>
      <lineSegments geometry={lineGeo}><lineBasicMaterial color="#8B7CFF" transparent opacity={0.22} /></lineSegments>
      <points ref={points}>
        <bufferGeometry><bufferAttribute attach="attributes-position" args={[pulsePos, 3]} /></bufferGeometry>
        <pointsMaterial color="#4FD1FF" size={0.07} toneMapped={false} sizeAttenuation />
      </points>
    </group>
  );
}

export default function NeuralHero() {
  const wrap = useRef(null);
  const [ok] = useState(() => hasWebGL());
  const [visible, setVisible] = useState(true);
  const [tabVisible, setTabVisible] = useState(true);
  const [level, setLevel] = useState(0);          // 0 pun kvalitet, 1 bez bloom-a, 2 i manje neurona
  const mobile = typeof window !== "undefined" && window.matchMedia("(max-width: 768px)").matches;
  const base = mobile ? 80 : 180;
  const count = level >= 2 ? Math.round(base * 0.6) : base;

  useEffect(() => {
    const io = new IntersectionObserver(([e]) => setVisible(e.isIntersecting), { threshold: 0 });
    if (wrap.current) io.observe(wrap.current);
    const vis = () => setTabVisible(!document.hidden);
    document.addEventListener("visibilitychange", vis);
    return () => { io.disconnect(); document.removeEventListener("visibilitychange", vis); };
  }, []);

  if (!ok) return null;
  const running = visible && tabVisible;
  return (
    <div ref={wrap} aria-hidden="true" className="neural-wrap">
      <Canvas dpr={[1, 1.5]} camera={{ position: [0, 0, 6.2], fov: 50 }} frameloop={running ? "always" : "never"}
        gl={{ antialias: false, powerPreference: "high-performance" }} style={{ pointerEvents: "none" }}>
        <PerformanceMonitor onDecline={() => setLevel((l) => Math.min(2, l + 1))} />
        <Network key={count} count={count} running={running} />
        {level < 1 && <EffectComposer><Bloom intensity={1.2} luminanceThreshold={0.2} mipmapBlur /></EffectComposer>}
      </Canvas>
    </div>
  );
}
