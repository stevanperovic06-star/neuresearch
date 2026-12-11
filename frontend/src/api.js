// Adresa API-ja dolazi iz VITE_API_URL (podešava se na Vercel-u); kosa crta na kraju se skida.
const BASE = (import.meta.env.VITE_API_URL || "").replace(/\/+$/, "");

const WAKE_AFTER_MS = 3000;   // poslije ovoga prikazujemo "Budimo server"
const TOTAL_TIMEOUT_MS = 70000;
const RETRIES = 3;
const RETRY_PAUSE_MS = 5000;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const wakeListeners = new Set();
export const onWaking = (fn) => { wakeListeners.add(fn); return () => wakeListeners.delete(fn); };
const emitWaking = (v) => wakeListeners.forEach((fn) => fn(v));

export async function api(path, options = {}) {
  const deadline = Date.now() + TOTAL_TIMEOUT_MS;
  let lastError;
  for (let attempt = 0; attempt < RETRIES; attempt++) {
    const ctrl = new AbortController();
    const timeout = setTimeout(() => ctrl.abort(), Math.max(1000, deadline - Date.now()));
    const wake = setTimeout(() => emitWaking(true), WAKE_AFTER_MS);
    try {
      const res = await fetch(BASE + path, { ...options, signal: ctrl.signal });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return await res.json();
    } catch (e) {
      lastError = e;
      if (Date.now() + RETRY_PAUSE_MS >= deadline) break;
      await sleep(RETRY_PAUSE_MS);
    } finally {
      clearTimeout(timeout);
      clearTimeout(wake);
      emitWaking(false);
    }
  }
  throw lastError;
}
