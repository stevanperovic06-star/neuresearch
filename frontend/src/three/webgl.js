// Bez WebGL-a se 3D ne prikazuje (stranica ostaje sa CSS gradijentom).
export function hasWebGL() {
  try {
    const c = document.createElement("canvas");
    return !!(c.getContext("webgl2") || c.getContext("webgl"));
  } catch { return false; }
}
