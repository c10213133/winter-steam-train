// What the places away from the railway share (market.js, coach.js, mashu.js, io.js, falls.js): camera, small helpers, ground of snow, a panel for a game.
import * as THREE from 'three';
import { Grow, snowMat, landU } from './land.js';
import { quake } from './shots.js';
export const PI = Math.PI, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, ease = k => sm(0, 1, k);
export const mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k), way = (P, k) => { const n = P.length - 1, x = clamp(k, 0, 1) * n, i = Math.min(n - 1, x | 0), f = x - i, a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(n, i + 2)]; return b.map((_, j) => .5 * (2 * b[j] + (c[j] - a[j]) * f + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * f * f + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * f * f * f)); };
export const upright = () => innerWidth < innerHeight, tw = (tall, wide) => upright() ? tall : wide; // upright or lying picture
// a camera of our own in a cutscene, in the coordinates of the place. tall: degrees more on an upright phone, amp: how much of the shaking of the road
export function cam(api, p, l, fov, tall = 14, amp = 0) { const c = api.camera, o = api.off; c.rotation.order = 'XYZ'; c.position.set(p[0] + o.x, p[1], p[2] + o.z); c.lookAt(l[0] + o.x, l[1], l[2] + o.z); fov += upright() ? tall : 0; if (Math.abs(c.fov - fov) > .05) { c.fov = fov; c.updateProjectionMatrix(); } quake(c, amp); }
// shadows and people follow what a film looks at; x === null ends it. wide: half the width of the shadow map in metres
export function eyeOn(w, api, x, y, q, wide = 24) { if (x === null) w.watched = null; else (w.watched ||= new THREE.Vector3()).set(x + api.off.x, y, q + api.off.z); const s = w.sun.shadow.camera; w.sun.shadow.normalBias = x === null ? .035 : .014 + wide * .0027; if (s.right !== wide) { s.left = s.bottom = -wide; s.right = s.top = wide; s.updateProjectionMatrix(); } }
export function watch(w) { if (!w.watched) { w.watched = null; const up = w.update; w.update = function (dt, t, f) { up.call(this, dt, t, this.watched || f); }; } } // once at the start of a day
export const shown = (api, on) => { for (const b of [api.big, api.cub]) b.root.visible = on; };
export const slim = (api, on) => { for (const b of [api.big, api.cub]) { if (on) { b.full_ ??= b.furMax; b.furMax = Math.min(b.full_, b.pre === 'A' ? 15 : 10); } else if (b.full_) { b.furMax = b.full_; b.full_ = undefined; } } };
export const stand = (api, b, x, z, yaw, y = 0) => { b.l.set(x, y, z); b.vel.set(0, 0, 0); b.yaw = b.root.rotation.y = yaw; b.ground = true; b.root.visible = true; b.look = null; };
export const flakes = (w, api, s, dt, off) => { landU.i.value = 0; s.u.t.value += dt; s.u.eye.value.copy(api.camera.position).sub(api.off); s.u.h.value = w.renderer.domElement.height; s.u.off.value = off || 0; }; // s: snowfall() of train.js
// a piece of ground: height f(x, z), lines X and Z (close where the eye is), K(x, z, y) -> [snow, what is below, gloss, lamp] as in land.js, colour C(x, z, y) of bare ground
export function ground(g, f, X, Z, K = () => [1, 0, 0, 0], C = () => [.735, .745, .76], name = 'ground') {
  const b = new Grow(5), S = b.S, n = X.length, N = new THREE.Vector3(); for (const z of Z) for (const x of X) { const y = f(x, z), e = .12; S.P.push(x, y, z); N.set(f(x - e, z) - f(x + e, z), 2 * e, f(x, z - e) - f(x, z + e)).normalize(); S.N.push(N.x, N.y, N.z); S.C.push(...C(x, z, y)); S.K.push(...K(x, z, y)); }
  for (let j = 0; j < Z.length - 1; j++) for (let i = 0; i < n - 1; i++) { const a = j * n + i; S.I.push(a, a + n, a + n + 1, a, a + n + 1, a + 1); } const m = b.mesh(g, name); return m;
}
export const lines = (a, b, step) => { const n = Math.max(1, Math.round((b - a) / step)); return Array.from({ length: n + 1 }, (_, i) => a + (b - a) * i / n); };
// the panel of events.js for a game: open(html), close(), box; run(api, (k, dt, end) => ...) calls it every frame until end() or Skip
export { box, open, close, scene as run, yen } from './events.js';
