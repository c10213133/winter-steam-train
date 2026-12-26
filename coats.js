// The coat of Big Bear: a dark brown head with a white muzzle, a brown cape round chest and shoulders, brown arms and hips; white belly, back and paws.
// Every point of a part (its own units; u v w = -1 .. 1 across, up, to the front) is told how brown it is, once, when the bear is put together.
import * as THREE from 'three';
const sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }, WHITE = [.80, .765, .70], BROWN = [.062, .029, .015];
const wob = (x, y, z) => .05 * Math.sin(x * 19 + y * 7) + .05 * Math.sin(y * 17 + z * 11 + 1) + .03 * Math.sin(z * 31 + x * 23); // no edge of a coat is a ruler's line
const brown = (part, u, v, w) => { const q = wob(u, v, w), A = Math.abs(u);
  if (part === 'ear') return 1; if (part === 'arm') return sm(-.45, -.2, v + q); if (part === 'leg') return sm(-.25, .05, v + q); if (part === 'head') return Math.max(sm(.28, .12, w + q), sm(-.95, -.7, v + q));
  const chest = sm(-.05, .25, w) * sm(.30, .44, v + q * .9 - .16 * (1 - Math.min(1, A * 1.6)) + .10 * A), cape = sm(.34, .46, v + q * .9), hips = sm(-.38, -.52, v + q * .9 + .10 * A); return Math.max(chest, sm(.25, -.05, w) * Math.max(cape, hips)); };
export function dye(o, name) { // o: a mesh of the model with the material "fur"
  const g = o.geometry, P = g.attributes.position, n = P.count, c = new Float32Array(n * 3), part = (/ear|arm|leg|head/.exec(name) || ['body'])[0], v = new THREE.Vector3(), b = new THREE.Box3().setFromBufferAttribute(P), m = b.getCenter(new THREE.Vector3()), h = b.getSize(new THREE.Vector3()).multiplyScalar(.5);
  for (let i = 0; i < n; i++) { v.fromBufferAttribute(P, i); const k = Math.min(1, Math.max(0, brown(part, (v.x - m.x) / h.x, (v.y - m.y) / h.y, (v.z - m.z) / h.z))); for (let j = 0; j < 3; j++) c[i * 3 + j] = WHITE[j] ** (1 - k) * BROWN[j] ** k; }
  const q = g.clone(); q.setAttribute('color', new THREE.BufferAttribute(c, 3)); return q;
}
export const DARK = new THREE.Color(.118, .060, .034); // the short hair of the face: as bright as the long hair round it, which catches more light
export const SKIN = { faceA: new THREE.Color('#efe4d2'), lidA: new THREE.Color(.075, .036, .020), innerA: new THREE.Color('#8a5f4a') };
