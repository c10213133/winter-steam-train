// Sitting down: the pose of a seated bear (called by Bear.animate in actors.js), and the free seats of a place (seating, see below).
// A seated bear stands with its root on the cushion: root.position is the point under its bottom, facing away from the back of the seat.
import * as THREE from 'three';
import * as A from './audio.js';
const PI = Math.PI, clamp = (v, a, b) => v < a ? a : v > b ? b : v, mix = (a, b, k) => a + (b - a) * k, smooth = k => k * k * (3 - 2 * k), ramp = (t, a, b) => smooth(clamp((t - a) / (b - a), 0, 1)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));

// ---- the pose, as a row of numbers. Everything glides from one row to the next, so any pose can follow any other ----
// h: how far the lowest point lies above the origin of the model; pitch, roll, twist of the trunk; sx sy sz: how the soft body settles; up, out, toe, knee: the legs; thigh, shin: how flat they lie;
// hz hx: hips forward and apart; a.. b..: left and right arm; nx ny nz: the head; bz: the arms a little to the front; army: shoulders sink
const K = ['h', 'pitch', 'roll', 'twist', 'sx', 'sy', 'sz', 'up', 'out', 'toe', 'knee', 'thigh', 'shin', 'hz', 'hx', 'ax', 'ay', 'az', 'bx', 'by', 'bz', 'nx', 'ny', 'nz', 'armz', 'army'], I = Object.fromEntries(K.map((k, i) => [k, i])), N = K.length;
const STAND = { h: 0, sx: 1, sy: 1, sz: 1, thigh: 1, shin: 1, az: .08, bz: -.08 }, row = o => Float32Array.from(K, k => o[k] ?? STAND[k] ?? 0);
export const BOTTOM = .216; // from the hips down to the seat, in units of the model
const POSE = { // A: Big Bear, B: Middle Bear
  A: {
    table: { pitch: -.05, sx: 1.06, sy: .96, sz: .92, up: -.91, out: .10, toe: .10, knee: .70, thigh: .58, shin: .66, hz: .08, ax: -.56, ay: 0, az: -.10, bx: -.56, by: 0, bz: .10, armz: .05, army: -.10 },
    free: { pitch: -.06, sx: 1.05, sy: .96, sz: .95, up: -1.32, out: .16, toe: .16, knee: .62, thigh: .92, shin: .92, hz: .05, ax: -.62, az: -.05, bx: -.62, bz: .05 },
  },
  B: {
    table: { pitch: -.05, sx: 1.05, sy: .97, sz: .96, up: -1.46, out: .16, toe: .12, knee: .16, thigh: .95, shin: 1, hz: .06, ax: -.62, az: -.04, bx: -.62, bz: .04 },
    free: { pitch: -.05, sx: 1.05, sy: .97, sz: .96, up: -1.46, out: .16, toe: .12, knee: .16, thigh: .95, shin: 1, hz: .06, ax: -.62, az: -.04, bx: -.62, bz: .04 },
    kneel: { h: .10, pitch: .07, up: -.16, knee: 1.66, out: .10, thigh: 1, shin: .62, ax: -1.75, az: .10, bx: -1.75, bz: -.10 },
  },
};
POSE.A.kneel = POSE.B.kneel;
for (const k of ['A', 'B']) for (const n in POSE[k]) { const p = POSE[k][n]; p.h ??= .5 - BOTTOM * p.sy; POSE[k][n] = row(p); }

const _q = new Float32Array(N), sq = (o, x, y, z) => { const m = o.userData.squash ||= new THREE.Matrix4(); m.makeScale(x, y, z); };
const STAND_ = row({}), _a = new THREE.Vector3(), _b = new THREE.Vector3(), HAND = .60;
const aim = (b, n, w, at) => { // an arm points at a place in the world, w: how much
  if (!(w > .002)) return; const o = b.p['arm' + n]; _a.copy(at); b.p.body.worldToLocal(_a).sub(o.position).normalize(); const x = Math.atan2(-_a.z, -_a.y), z = Math.asin(clamp(_a.x, -1, 1)), r = o.rotation; r.x += wrap(x - r.x) * w; r.y += (0 - r.y) * w; r.z += wrap(z - r.z) * w; };
export const palm = (b, n, v) => { const o = b.p['arm' + n]; o.updateWorldMatrix(true, false); return o.localToWorld(v.set(0, -HAND, .075)); };
// b.sit: { kind, k: 0 standing .. 1 seated, look: a place in the world or null, lean: -1 .. 1 to the side, doze: 0 .. 1, tuck: legs drawn up in the air, bow: forward, L and R: [how much, place] for the paws, rock: the train }
export function seated(b, dt, t) {
  const S = b.sit, P = b.p, s = b.scale, T = POSE[b.pre][S.kind], first = !S.v, v = S.v ||= Float32Array.from(T), g = first ? 1 : Math.min(1, dt * (S.quick || 5)); for (let i = 0; i < N; i++) v[i] += (T[i] - v[i]) * g;
  const q = _q, k = S.k; for (let i = 0; i < N; i++) q[i] = STAND_[i] + (v[i] - STAND_[i]) * k;
  const p = i => q[I[i]], rest = b.rest0 ||= Object.fromEntries(['armL', 'armR', 'head', 'legL', 'legR', 'body'].map(n => [n, P[n].position.clone()]));
  // breathing, the sway of the train, a landing that is felt in the belly
  const B = b.pre === 'B', br = Math.sin(t * (S.doze > .5 ? 1.05 : 1.75) + s * 5), rock = (S.rock || 0) * k, sway = rock * (Math.sin(t * 1.63 + s) * .012 + Math.sin(t * 4.3 + s * 3) * .005), jig = rock * Math.sin(t * 7.1 + s * 2) * .004;
  S.y ??= 0; S.vy ??= 0; const h_ = Math.min(.034, dt); S.vy += (-S.y * 190 - S.vy * 13) * h_; S.y += S.vy * h_; const drop = clamp(S.y, -.22, .10);
  // the head looks where something is: first the eyes of a bear, that is the whole head, then a little of the shoulders
  let wy = 0, wx = .05; if (S.look) { const r = b.root.position, ex = S.look.x - r.x, ez = S.look.z - r.z; wy = clamp(wrap(Math.atan2(ex, ez) - b.root.rotation.y), -1.12, 1.12); wx = clamp(-Math.atan2(S.look.y - r.y - 1.02 * s, Math.max(.4, Math.hypot(ex, ez))), -.45, .55); }
  S.gy ??= 0; S.gx ??= 0; const f = Math.min(1, dt * 4.5); S.gy += (wy - S.gy) * f; S.gx += (wx - S.gx) * f; const z_ = S.dz = (S.dz || 0) + ((S.doze || 0) - (S.dz || 0)) * Math.min(1, dt * 1.6), l_ = S.ln = (S.ln || 0) + ((S.lean || 0) - (S.ln || 0)) * Math.min(1, dt * 2.2), bow = S.bw = (S.bw || 0) + ((S.bow || 0) - (S.bw || 0)) * Math.min(1, dt * 5);
  const wv = Math.min(1, b.wave * 5), eat = b.eat > 0 ? Math.min(1, b.eat * 4) : 0, chew = Math.sin(t * 12) * eat;
  const h = p('h') * s, pi = p('pitch') + (bow + z_ * .05 + br * .006) * k + jig, ro = p('roll') - l_ * .24 * k + sway, rig = b.rig; rig.scale.setScalar(s); rig.rotation.set(pi, 0, ro);
  rig.position.set(h * Math.sin(ro), -h * Math.cos(pi) * Math.cos(ro), -h * Math.sin(pi)); // turns about the point it sits on
  const y = p('sy') * (1 + drop) + br * .008 * k, w = 1 - drop * .45 + br * .006 * k; P.body.rotation.set(0, p('twist') + S.gy * .16 * k * (1 - z_), 0); sq(P.body, p('sx') * w, y, p('sz') * w);
  // the bottom stays on the cushion while the body is pressed together
  rig.position.y += (y - p('sy')) * BOTTOM * s * k; const tuck = S.tuck || 0, kick = S.kick ?? 1;
  for (const [n, d] of [['L', 1], ['R', -1]]) {
    const a = d > 0 ? 'a' : 'b', L = P['leg' + n], H = P['shin' + n], A_ = P['arm' + n], r = rest['leg' + n], c = rest['arm' + n], sw = Math.sin(t * (B ? 2.6 : 1.5) + (d > 0 ? 0 : 2.4)) * kick * k * (.5 + .5 * Math.sin(t * .31 + s * 4));
    L.position.set(r.x + d * p('hx'), r.y, r.z + p('hz')); L.rotation.set(p('up') - (bow + z_ * .05) * k - tuck * .55 + (B ? Math.max(0, sw) * -.10 : 0), d * (p('toe') + (B ? sw * .10 : 0)), d * p('out')); H.rotation.x = p('knee') + tuck * .75 + (B ? sw * .06 : sw * .09 + rock * Math.sin(t * 1.63 + 1) * .03); sq(L, 1, 1, p('thigh')); sq(H.children[0], 1, 1, p('shin'));
    A_.position.set(c.x * p('sx'), c.y * y + p('army') + (br * .006 - z_ * .02) * k, c.z + p('armz')); A_.rotation.set(p(a + 'x') + br * .012 - tuck * .4, p(a + 'y'), p(a + 'z') + d * (br * .010 + tuck * .35));
  }
  const nod = z_ * (.40 + .05 * br), ny = p('ny') + S.gy * .78 * k * (1 - z_ * .85), nx = p('nx') + (S.gx + bow * -.5) * k * (1 - z_) + nod + chew * .05 + .06 * eat; P.head.position.set(rest.head.x, rest.head.y * y, rest.head.z); P.head.rotation.set(nx, ny, p('nz') - ro * .6 - l_ * .22 * k + S.gy * .05 * k);
  if ((S.L && S.L[0] > .002) || (S.R && S.R[0] > .002)) { b.root.updateMatrix(); b.root.updateWorldMatrix(true, false); rig.updateMatrix(); P.body.updateWorldMatrix(true, false); if (S.L) aim(b, 'L', S.L[0], S.L[1]); if (S.R) aim(b, 'R', S.R[0], S.R[1]); }
  if (wv > 0) { const r = P.armR.rotation, q_ = Math.sin(t * 10.5); r.x += (-2.7 - r.x) * wv; r.z += (-.32 + q_ * .36 - r.z) * wv; r.y *= 1 - wv; P.head.rotation.z -= .10 * wv; }
  // hat, ears: they come along late
  const hat = b.spring(12, clamp(-S.vy * .05 - bow * .1, -.12, .12), h_), flap = b.spring(20, clamp(S.vy * .25 + jig * 6, -.5, .5), h_), te = Math.sin(t * .9 + s * 7) > .96 ? Math.sin(t * 40) * .16 : 0; if (b.hat) { b.hat.rotation.x = hat; b.hat.rotation.z = sway * 2; } P.earL.rotation.z = te - flap * .5; P.earR.rotation.z = -te + flap * .5; P.earL.rotation.x = P.earR.rotation.x = -flap * .5 + z_ * .2;
}
// for a scene of its own: a bear in a pose, without a seat. Every frame: b.sit.beat = time
export const settle = (b, kind) => { b.sit = { kind, k: 1, rock: 1, kick: 0 }; return b.sit; };
// back to a standing bear: every joint where it was
export function unseat(b) {
  const r = b.rest0; b.sit = null; b.S.fill(0, 0, 0); for (const i of [0, 4, 8, 12, 16, 20]) b.S[i] = b.S[i + 1] = 0; if (!r) return; for (const n in r) b.p[n].position.copy(r[n]);
  for (const o of [b.p.body, b.p.legL, b.p.legR, b.p.shinL.children[0], b.p.shinR.children[0]]) o.userData.squash = null; b.p.shinL.rotation.x = b.p.shinR.rotation.x = 0; b.p.body.rotation.set(0, 0, 0); stow(b, null);
}
// the backpack is put down: at: its matrix in the world, or null when it hangs on the shoulders. The straps fall flat
const _f = new THREE.Matrix4(), _p0 = new THREE.Vector3(), _q0 = new THREE.Quaternion(), _s0 = new THREE.Vector3(), _p1 = new THREE.Vector3(), _q1 = new THREE.Quaternion(), _s1 = new THREE.Vector3();
export function stow(b, at, k = 1) {
  const o = b.p.backpack, t = b.p.straps; if (!o || !t) return; if (!at || k <= 0) { o.userData.stow = t.userData.stow = null; return; } const m = o.userData.stow ||= new THREE.Matrix4();
  if (k < 1) { o.updateWorldMatrix(true, false); o.matrixWorld.decompose(_p0, _q0, _s0); at.decompose(_p1, _q1, _s1); const e = smooth(k); _p0.lerp(_p1, e); _p0.y += .25 * Math.sin(e * PI) * b.scale; m.compose(_p0, _q0.slerp(_q1, e), _s0.lerp(_s1, e)); } else m.copy(at);
  { const e = smooth(clamp(k, 0, 1)); _f.identity(); _f.elements[10] = mix(1, .07, e); _f.elements[14] = mix(0, .09, e); } (t.userData.stow ||= new THREE.Matrix4()).multiplyMatrices(m, _f);
}

// ================================================================ the seats of a place ================================================================
// A seat: { x, y, z: the middle of the cushion, its upper face; r: where it faces; s: side of the car (-1, 1) or 0; kind: 'table' | 'free'; zb, zc: how far before the back the two bears sit;
//   bay: the seat across the table; w: 'win' when it looks at the window by itself; gate: how one gets in: 'side' over the arm rest, 'front'; car }
export const seatAt = (q, lx, lz, o) => { const c = Math.cos(q.r), n = Math.sin(q.r); return o.set(q.x + lx * c + lz * n, q.y, q.z - lx * n + lz * c); };
export function carSeats(cars) { // as they are set out in inside.js
  const L = [], add = o => (L.push({ zb: .135, zc: .03, gate: 'side', ...o }), L[L.length - 1]), bay = (k, s, c, y = 0) => { const a = add({ car: k, x: s * 1.18, y: y + .52, z: cars[k] + c - .68, r: 0, s, kind: 'table', mid: cars[k] + c }), b = add({ car: k, x: s * 1.18, y: y + .52, z: cars[k] + c + .68, r: PI, s, kind: 'table', mid: cars[k] + c }); a.bay = b; b.bay = a; };
  for (let i = 1; i < 8; i++) { bay(0, 1, -7 + 2 * i, .1); add({ car: 0, x: -.93, y: .52, z: cars[0] - 7 + 2 * i, r: -PI / 2, s: -1, kind: 'free', win: true, mid: cars[0] - 7 + 2 * i }); }
  for (const i of [4, 5, 6, 7]) for (const s of [-1, 1]) bay(1, s, -7 + 2 * i); bay(1, -1, -1);
  for (let i = 0; i < 8; i++) for (const s of [-1, 1]) if (!(i === 3 && s > 0)) bay(2, s, -7 + 2 * i); L.forEach((q, i) => { q.i = i; }); return L;
}
export const bench = (x, z) => ({ x, y: .44, z, r: -PI / 2, s: 0, kind: 'free', zb: .055, zc: -.055, gate: 'front', wide: 1, mid: z });
const $ = i => document.getElementById(i), V3 = THREE.Vector3;

let driver = null; const LONG = { sip: 6.2, cub: 6.4, share: 8.4, nose: 10, nap: 15, point: 4.4, doze: 12 };
// z: the place, w: the world. Everything that has to do with sitting while playing; the scenes of the story use put() and pose()
export function seating(z, w, g, seats, o = {}) {
  const Z = z.off?.[1] || 0, OFF = new V3(z.off?.[0] || 0, 0, Z), old = z.thing, after = z.after, E = []; let api = null, on = null, out = false, mixK = 1, act_ = null, idle = 4, ev = null, evT = 0, last = '', near = null, look0 = 0;
  const fromP = new V3(), fromL = new V3(), eye = new V3(), to = new V3(), dir = new V3(), v = new V3(), v2 = new V3(), v3 = new V3(), m4 = new THREE.Matrix4(), hid = new Set(), GAZE = [new V3(), new V3()], HANDS = [0, 1, 2, 3].map(() => [0, new V3()]);
  // ---- things for the paws: two mugs, two tangerines. In the car the mugs are made like everything else there (o.mug) ----
  const prop = (geo, c) => { const G = geo.index ? geo.toNonIndexed() : geo, n = G.attributes.position.count, C = new Float32Array(n * 3), k = new THREE.Color(); G.deleteAttribute('uv'); for (let i = 0; i < n; i++) { k.set(c(G.attributes.position.getX(i), G.attributes.position.getY(i))); k.toArray(C, i * 3); } G.setAttribute('color', new THREE.BufferAttribute(C, 3)); G.computeVertexNormals(); return G; };
  const smoothBall = new THREE.SphereGeometry(.030, 18, 12).scale(1, .88, 1), MAT = seating.mat ||= new THREE.MeshLambertMaterial({ vertexColors: true }), ORANGE = seating.orange ||= (() => { const G = smoothBall, n = G.attributes.position.count, C = new Float32Array(n * 3), k = new THREE.Color(); G.deleteAttribute('uv'); for (let i = 0; i < n; i++) { const y = G.attributes.position.getY(i); k.set(y > .0255 ? '#5a7a30' : y < -.0255 ? '#c96a18' : '#ec8420').multiplyScalar(.95 + .08 * Math.sin(i * 7.3)); k.toArray(C, i * 3); } G.setAttribute('color', new THREE.BufferAttribute(C, 3)); return G; })();
  const fruit = [0, 1].map(() => { const m = new THREE.Mesh(ORANGE, MAT); m.visible = false; m.userData.live = true; m.castShadow = false; g.add(m); return m; }), mugs = o.mugs || [];
  let crowd = [], crowdT = -9; const people = () => { const t = api ? api.T() : 0; if (Math.abs(t - crowdT) > 1.5 || !crowd.length) { crowdT = t; crowd = w.people.filter(p => p.root.parent && (p.root.parent === g || w.under(p.root, g))); } return crowd; }, /* asked every frame, looked up now and then */ pz = p => { const q = p.root.position; return q; };
  const taken = q => { const t = api ? api.T() : 0; if (q.t0 === undefined || Math.abs(t - q.t0) > .7) { q.t0 = t; q.full = full_(q); } return q.full; }, full_ = q => { if (q.no) return true; const P = people(); for (const p of P) { if (p.shown === false || p.route) continue; const e = pz(p), dx = e.x - q.x, dz = e.z - q.z, c = Math.cos(q.r), n = Math.sin(q.r), lx = dx * c - dz * n, lz = dx * n + dz * c; if (Math.abs(lx) < (q.wide || .5) + .1 && lz > -.35 && lz < .45) return true; } return false; };
  // who sits where. One bear opposite the other when that seat is free, else side by side: the big one inside, the small one at the aisle
  function plan(q, a) {
    const A_ = a.pre === 'A' ? 0 : 1, both = q.bay && !taken(q.bay) && !o.beside; if (both) return { q, side: false, at: A_ ? { A: q.bay, B: q } : { A: q, B: q.bay }, lx: { A: 0, B: 0 } };
    const c = Math.cos(q.r), full = d => people().reduce((n, p) => { const h = (pz(p).z - q.z) * d; return n + (p.shown !== false && pz(p).x < -.4 && h > .4 && h < 3.2 ? 1 : 0); }, 0), e = q.gate === 'front' ? 1 : q.win ? (full(1) - full(-1) || (api.act.l.z > q.z ? -1 : 1)) < 0 ? 1 : -1 : /* at the window the small one sits on the side from which the lens can look along */ Math.sign(-q.s * c) || 1; return { q, side: true, e, at: { A: q, B: q }, lx: q.wide ? { A: -.30, B: .24 } : { A: -.125 * e, B: .345 * e } };
  }
  const free = (x, y, skip) => z.rects.some(([a, c, d, e]) => x > a + .37 && x < c - .37 && y > d + .37 && y < e - .37) && !z.cols.some(([a, c, d, e, top]) => top > .12 && x > a - .37 && x < c + .37 && y > d - .37 && y < e + .37) && !people().some(p => p.shown !== false && Math.hypot(pz(p).x - x, pz(p).z - y) < .62) && !(skip && Math.hypot(skip.x - x, skip.z - y) < .5);
  // where a bear stands before it sits down and after it got up: a free place in the aisle, or in front of the bench
  function stand(q, lx, skip) {
    const T = []; if (q.gate === 'front') { for (const d of [0, .6, -.6, 1.2, -1.2, 1.8, -1.8]) for (const f of [.72, 1.0, 1.4]) { seatAt(q, lx + d, f, v); T.push([v.x, v.z]); } } else for (const d of [0, .35, -.35, .7, -.7, 1.1, -1.1, 1.5, -1.5, 2, -2, 2.6, -2.6, 3.4, -3.4]) for (const x of q.win ? [.05, .25, .42] : [q.s * .30, 0, -q.s * .30, q.s * .43, -q.s * .43]) T.push([x, q.z + d]);
    for (const [x, y] of T) if (free(x, y, skip)) return new V3(x, 0, y); for (let d = 0; d < 9; d += .3) for (const s of [-1, 1]) if (free(0, q.z + d * s, skip)) return new V3(0, 0, q.z + d * s); return new V3(clamp(q.x, -.4, .4), 0, q.z);
  }
  function packPlace(q) { // the net over the seat when nothing lies there; on the platform beside the bench
    const B = api.big, s = B.scale; if (q.gate === 'front') return new THREE.Matrix4().compose(seatAt(q, -1.32, .02, new V3()).setY(.405 * s).add(OFF), new THREE.Quaternion().setFromEuler(new THREE.Euler(-.06, q.r + .25, 0)), new V3(s, s, s));
    const L = o.bags || []; let at = q.z; for (const d of [0, .3, -.3, .6, -.6, .9, -.9, 1.2, -1.2, 1.5, -1.5]) if (!L.some(([S, y]) => S === q.s && Math.abs(y - (q.z + d)) < .74)) { at = q.z + d; break; }
    const d = .56, m = new THREE.Matrix4().makeBasis(new V3(-q.s * -.72 * s, .10 * s, 0), new V3(0, 0, q.s * -s), new V3(0, -d * s, 0)); if (m.determinant() < 0) m.makeBasis(new V3(-q.s * .72 * s, .10 * s, 0), new V3(0, 0, q.s * -s), new V3(0, -d * s, 0)); m.setPosition(q.s * 1.505 + OFF.x, 2.175 + .125 * d * s, at - q.s * -.03 + OFF.z); return m;
  }
  const seatPos = (e, v) => { seatAt(e.q, e.lx, e.q[e.b.pre === 'A' ? 'zb' : 'zc'], v); return v; };
  const make = (b, P, skip) => { const q = P.at[b.pre], e = { b, q, lx: P.lx[b.pre], side: P.side, ph: 'go', t: 0, from: b.l.clone(), yaw0: b.root.rotation.y, st: stand(q, P.lx[b.pre], skip), pack: null }; e.at = seatPos(e, new V3()); return e; };
  const pose = e => { const S = e.b.sit = e.b.sit || {}; S.kind = e.q.kind; S.k ??= 0; S.rock = o.rock ? 1 : 0; S.kick = 1; S.lean = 0; S.doze = 0; S.bow = 0; S.tuck = 0; return S; };

  function begin(q, a) {
    api = a; const P = on = plan(q, api.act), first = make(api.act, P, null), second = make(api.fol, P, first.st); E.length = 0; E.push(first, second); second.wait = P.side ? .55 : .12; for (const e of E) e.b.job = e.b.jw = 0; api.inp.x = api.inp.z = 0; out = false; mixK = 0; fromP.copy(api.camera.position); fromL.copy(api.look); ev = null; idle = 5; act_ = api.act; const bn = $('bn'); keep = bn.hidden ? null : [bn.textContent, bn.onpointerdown, bn.onclick]; /* a surprise is waiting for an answer: its button comes back afterwards */ bn.hidden = true; P.pack = packPlace(P.at.A); P.yaw = null; api.pitch = .17; api.play('ui', .5); aimCam(true); hud(); }
  let sitT = 0, keep = null;
  const walkTo = (e, dt) => { const b = e.b, x = e.st.x - b.l.x, y = e.st.z - b.l.z, d = Math.hypot(x, y), sp = Math.min(3.4, d * 5 + .5); e.t += dt; if (d < .05 || e.t > 2.4) { b.vel.set(0, 0, 0); return true; } b.vel.set(x / d * sp, 0, y / d * sp); const m = Math.min(d, sp * dt); b.l.x += x / d * m; b.l.z += y / d * m; b.l.y += (0 - b.l.y) * Math.min(1, dt * 10); b.yaw = Math.atan2(x, y); return false; };
  function step(e, dt) { // one bear, one frame: walk, gather, up and over, sit; and back
    const b = e.b, r = b.root.rotation, y1 = e.q.y; b.ground = true;
    if (e.ph === 'go') { if ((e.wait -= dt) > 0) { b.vel.set(0, 0, 0); return; } if (walkTo(e, dt)) { e.ph = 'low'; e.t = 0; b.S[9] -= 1.5; } return; }
    if (e.ph === 'low') { b.vel.set(0, 0, 0); b.yaw = e.q.gate === 'front' ? e.q.r : r.y; e.t += dt; const turned = Math.abs(wrap(b.yaw - r.y)) < .25; if (e.t > .20 && (turned || e.t > .7)) { e.ph = 'up'; e.t = 0; e.from.copy(b.l); e.yaw0 = r.y; if (e.side && b.pre === 'B' && E.some(k => k !== e && k.ph !== 'sit')) e.t = -.25; b.sit = null; } return; }
    if (e.ph === 'up') { const D = e.q.gate === 'front' ? .62 : b.pre === 'A' ? .74 : .60; e.t += dt; if (e.t < 0) return; const u = Math.min(1, e.t / D), S = pose(e), k = smooth(u), top = e.q.gate === 'front' ? .05 : .34; S.k = e.q.gate === 'front' ? ramp(u, .1, .95) : ramp(u, .04, .55); S.tuck = Math.sin(PI * clamp(u * 1.05, 0, 1)) * (e.q.gate === 'front' ? 0 : 1); b.l.lerpVectors(e.from, e.at, e.q.gate === 'front' ? k : ramp(u, .12, .96)); b.l.y = mix(0, y1, e.q.gate === 'front' ? S.k : ramp(u, .0, .55)) + top * Math.sin(PI * ramp(u, .02, 1)); r.y = b.yaw = e.yaw0 + wrap(e.q.r - e.yaw0) * ramp(u, .05, .9);
      if (b.pre === 'A') stow(b, on.pack, ramp(u, .15, .9)); if (u >= 1) { e.ph = 'sit'; e.t = 0; S.vy = b.pre === 'A' ? -2.3 : -1.7; S.tuck = 0; b.l.copy(e.at); api.play('step', b.pre === 'A' ? 2 : 1); if (b.pre === 'A') api.play('drop', .35); if (e.b === api.act) sitT = 0; } return; }
    if (e.ph === 'sit') { e.t += dt; b.vel.set(0, 0, 0); b.l.copy(e.at); r.y = b.yaw = e.q.r; if (b.pre === 'A') stow(b, on.pack, 1); return; }
    if (e.ph === 'down') { const D = b.pre === 'A' ? .60 : .50; e.t += dt; const u = Math.min(1, e.t / D), S = b.sit || pose(e), F = e.q.gate === 'front'; S.k = e.k0 * (1 - ramp(u, F ? .05 : .45, .96)); S.tuck = F ? 0 : Math.sin(PI * u); S.lean = S.doze = S.bow = 0; if (S.L) S.L[0] *= .8; if (S.R) S.R[0] *= .8; const k = ramp(u, 0, .88); b.l.lerpVectors(e.from, e.st, k); b.l.y = mix(e.from.y, 0, F ? smooth(u) : ramp(u, .42, 1)) + (F ? .04 : .30) * Math.sin(PI * ramp(u, 0, .9)); const to_ = e.face; r.y = b.yaw = e.yaw0 + wrap(to_ - e.yaw0) * ramp(u, .05, .9); if (b.pre === 'A') stow(b, on.pack, e.p0 * (1 - ramp(u, .1, .8))); if (u >= 1) { land(e); b.land = 1; b.S[9] -= 1.4; api.play('step', b.pre === 'A' ? 2 : 1); } }
  }
  const land = e => { const b = e.b; unseat(b); b.l.set(e.st.x, 0, e.st.z); b.vel.set(0, 0, 0); b.ground = true; b.look = null; b.wave = 0; b.root.visible = true; b.rig.position.set(0, 0, 0); b.rig.rotation.set(0, 0, 0); e.ph = 'off'; };
  function rise(a, quick) { // everybody up. quick: at once, for a scene or another place
    if (!on) return; api = a || api; nothing(); const [f, s] = E; let skip = null; for (const e of E) { if (e.ph === 'off') continue; if (e.ph !== 'go' && e.ph !== 'low') e.st = stand(e.q, e.lx, skip); else e.st = free(e.b.l.x, e.b.l.z, skip) ? e.b.l.clone().setY(0) : stand(e.q, e.lx, skip); skip = e.st; e.face = e.q.gate === 'front' ? e.q.r : Math.abs(wrap(api.yaw + PI)) < PI / 2 ? 0 : PI; }
    if (quick || E.every(e => e.ph === 'go' || e.ph === 'low')) { for (const e of E) land(e); done(); return; }
    for (const e of E) if (e.ph === 'go' || e.ph === 'low') land(e); else if (e.ph !== 'down' && e.ph !== 'off') { e.ph = 'down'; e.t = 0; e.from.copy(e.b.l); e.yaw0 = e.b.root.rotation.y; e.k0 = e.b.sit?.k ?? 0; e.p0 = e.b.pre === 'A' ? 1 : 0; if (e.b.sit) { e.b.sit.kind = e.q.kind; e.b.sit.look = null; } } out = false; hud();
  }
  function done() { on = null; out = false; if (driver === S_) driver = null; for (const p of hid) p.aside = false; hid.clear(); { const n = $('bn'); n.hidden = true; if (keep) { n.textContent = keep[0]; n.onpointerdown = keep[1]; n.onclick = keep[2]; n.hidden = false; keep = null; } } $('pr').hidden = true; props(); if (api) { for (const b of [api.big, api.cub]) b.root.visible = true; const a = api.act, y = a.root.rotation.y; api.camP.copy(api.camera.position); api.yaw = y + PI; api.pitch = .2; a.yaw = y; } }
  const nothing = () => { ev = null; for (const e of E) if (e.b.sit) { const S = e.b.sit; S.doze = S.lean = S.bow = 0; S.kind = e.q.kind; } for (const H of HANDS) H[0] = 0; props(); };
  const props = () => { for (const f of fruit) f.visible = false; if (on?.cups) return setCups(); mugs.forEach((m, i) => { m.visible = !!o.home; m.position.copy(m.home); m.rotation.set(0, i * 2.3 + .8, 0); m.scale.setScalar(i ? .82 : 1); }); };

  // ---- small events while they sit: tea, a tangerine for two, a nose at the glass, a nap ----
  const cupAt = (i, v) => { const e = E.find(k => (k.b.pre === 'A') === (i === 0)), q = e?.q; return !q ? null : q.kind === 'table' ? seatAt(q, e.lx + (i ? .0 : -.08), i ? .435 : .545, v).setY(q.y + .182) : null; };
  function setCups() { mugs.forEach((m, i) => { const p = cupAt(i, v); if (!p) { m.visible = !!o.home; return; } m.visible = true; m.rest = p.clone(); m.turn = E[i]?.q.r + 1.2 + i; m.position.copy(p); m.rotation.set(0, m.turn, 0); m.size = i ? .82 : 1; m.scale.setScalar(m.size); }); }
  const big = () => E.find(e => e.b.pre === 'A'), cub = () => E.find(e => e.b.pre === 'B'), H = (e, n) => { const S = e.b.sit, h = HANDS[(e.b.pre === 'A' ? 0 : 2) + (n === 'L' ? 0 : 1)]; S[n] = h; return h; };
  const mouth = (b, v, f = .50) => { b.p.head.updateWorldMatrix(true, false); return b.p.head.localToWorld(v.set(0, .02, f)); };
  function pick() { const B = big(), t = B.q.kind === 'table', L = []; if (t && mugs.length) L.push('sip', 'sip', 'cub'); L.push('share', 'point'); if (!on.side && t && B.q.s) L.push('nose', 'nose', 'doze'); if (on.side) L.push('nap', 'nap'); const l = L.filter(k => k !== last); return l[Math.random() * l.length | 0]; }
  const play_ = { // u: seconds. Every one of them gives back what it took
    sip(u) { const e = big(), n = nearHand(e) === 'L' ? 'R' : 'L', h = H(e, n), m = mugs[0], T = LONG.sip, a = ramp(u, .0, .55) * (1 - ramp(u, 5.4, 6.1)), up = ramp(u, .75, 1.6) * (1 - ramp(u, 4.2, 5.1)), tip = ramp(u, 1.6, 2.0) * (1 - ramp(u, 3.5, 4.0)); cupAt(0, v2).add(OFF); v2.y += .02; mouth(e.b, v3, .60).y -= .16 - .03 * tip; h[0] = a; h[1].lerpVectors(v2, v3, up); if (u > .3 && u < 5) e.b.sit.look = cub().b.root.position; hold(e, [n], m, up, tip * .55, u, .72, 5.1); if (u > 1.9 && u < 1.95) api.play('talk', .1); },
    cub(u) { const e = cub(), m = mugs[1], b_ = big().b; if (u > .3 && u < 5.4) e.b.sit.look = GAZE[1].copy(b_.root.position).setY(b_.root.position.y + .55); const a = ramp(u, .1, .6) * (1 - ramp(u, 5.6, 6.2)), up = ramp(u, .8, 1.5) * (1 - ramp(u, 4.4, 5.2)), tip = ramp(u, 1.7, 2.1) * (1 - ramp(u, 3.6, 4.0)); e.b.sit.bow = .42 * a * (1 - up); cupAt(1, v2).add(OFF); v2.y += .035; mouth(e.b, v3, .60); v3.y -= .02; for (const n of ['L', 'R']) { const h = H(e, n); h[0] = a; h[1].lerpVectors(v2, v3, up); } hold(e, ['L', 'R'], m, up, tip * .6, u, .8, 5.2); },
    share(u) { const A_ = big(), B_ = cub(), f = fruit, give = ramp(u, .7, 1.6) * (1 - ramp(u, 2.6, 3.2)), take = ramp(u, 1.5, 2.2) * (1 - ramp(u, 2.6, 3.1)), eatA = ramp(u, 3.6, 4.1) * (1 - ramp(u, 6.6, 7.2)), eatB = ramp(u, 2.9, 3.4) * (1 - ramp(u, 7.2, 7.8)); const hA = H(A_, on.side && on.e < 0 ? 'R' : 'L'), n = on.side && on.e < 0 ? 'R' : 'L', hB = H(B_, 'R'), hC = H(B_, 'L');
      v2.copy(B_.b.root.position); v2.y += .34; v2.lerp(A_.b.root.position, on.side ? .1 : .34); if (on.side) seatAt(B_.q, B_.lx, .34, v2).add(OFF).setY(B_.q.y + .30); mouth(A_.b, v3, .54); hA[0] = Math.max(give, eatA); hA[1].lerpVectors(v2, v3, eatA > give ? 1 : 0); mouth(B_.b, v3, .62); for (const h of [hB, hC]) { h[0] = Math.max(take, eatB); h[1].lerpVectors(v2, v3, eatB > .01 && u > 2.6 ? 1 : 0); } A_.b.sit.bow = .14 * give; B_.b.sit.bow = .20 * take;
      A_.b.sit.look = v2.y ? B_.b.root.position : null; if (u > 3.4 && u < 7.2) { A_.b.eat = Math.max(A_.b.eat, .2); B_.b.eat = Math.max(B_.b.eat, .2); }
      f[1].visible = u > .5 && u < 6.9; f[0].visible = u > 3.3 && u < 6.4; const one = f[1], two = f[0]; if (u < 2.55) palm(A_.b, n, one.position); else { palm(B_.b, 'L', v).add(palm(B_.b, 'R', v2)).multiplyScalar(.5); if (u < 2.9) { palm(A_.b, n, one.position); one.position.lerp(v, (u - 2.55) / .35); } else one.position.copy(v); } one.position.sub(OFF); one.scale.setScalar(u > 5.2 ? .6 : u > 4.2 ? .8 : ramp(u, .5, .8) || .01); palm(A_.b, n, two.position).sub(OFF); two.scale.setScalar(u > 5.4 ? .6 : ramp(u, 3.3, 3.6) || .01); },
    point(u) { const e = u, b = on.side ? big() : cub(), n = nearHand(b), h = H(b, n), k = ramp(u, .2, .8) * (1 - ramp(u, 3.4, 4.2)); outside(b, v2); h[0] = k; h[1].copy(v2); b.b.sit.look = v2; const o_ = b === big() ? cub() : big(); if (u > .9 && u < 3.8) o_.b.sit.look = v2; },
    nose(u) { const e = cub(), S = e.b.sit, k = ramp(u, .3, 1.2) * (1 - ramp(u, 8.4, 9.4)), q = e.q, a = Math.sign(q.s * Math.cos(q.r)); seatAt(q, a * .375, .02, v2).setY(q.y); e.at0 ||= e.at.clone(); e.b.l.lerpVectors(e.at0, v2, k); e.b.l.y += .05 * Math.abs(Math.sin(k * PI * 3)) * (k < 1 && k > 0 ? 1 : 0); e.b.root.rotation.y = e.b.yaw = q.r + a * PI / 2 * ramp(k, 0, .7); S.kind = k > .08 && u < 8.7 ? 'kneel' : q.kind; const w_ = ramp(u, 1.2, 1.7) * (1 - ramp(u, 7.9, 8.4)); for (const [n, d] of [['L', -1], ['R', 1]]) { const h = H(e, n); h[0] = w_; h[1].set(q.s * 1.80, q.y + .47, e.b.l.z + d * q.s * .13).add(OFF); } S.bow = .07 * w_; S.look = v3.set(q.s * 14, .9 + .3 * Math.sin(u), e.b.l.z + 5 * Math.sin(u * .9)).add(OFF); if (u > 3 && u < 3.1 && e.b.wave <= 0) big().b.sit.look = e.b.root.position; },
    nap(u) { const e = cub(), k = ramp(u, .4, 2.2) * (1 - ramp(u, 13.2, 14.4)), A_ = big(), d = Math.sign(A_.lx - e.lx); e.b.sit.lean = -d * -1.15 * k; e.b.sit.doze = k; e.b.sit.kick = 1 - k; A_.b.sit.lean = d * -.12 * k; const n = d < 0 ? 'L' : 'R', h = H(A_, n); h[0] = k * .85; seatAt(e.q, e.lx + (e.lx - A_.lx > 0 ? .20 : -.20), -.20, h[1]).add(OFF); h[1].y = e.q.y + (e.q.wide ? .50 : .80); /* the arm lies along the back of the seat */ if (k > .5) A_.b.sit.look = u % 7 < 2.4 ? e.b.root.position : outside(A_, v2); },
    doze(u) { const e = big(), k = ramp(u, .3, 3) * (1 - ramp(u, 10.6, 11)); e.b.sit.doze = k; if (u > 10.7 && u < 10.76) e.b.sit.vy = 1.6; if (u > 4 && u < 9.6) cub().b.sit.look = e.b.root.position; },
  };
  function hold(e, ns, m, up, tip, u, t0, t1) { if (!m) return; if (u < t0 || u > t1) { m.position.lerp(m.rest, u > t1 ? .35 : 1); m.rotation.set(0, m.turn, 0); return; } v.set(0, 0, 0); for (const n of ns) v.add(palm(e.b, n, v2)); v.multiplyScalar(1 / ns.length).sub(OFF); const y = e.b.root.rotation.y; const one = ns.length > 1 ? 0 : ns[0] === 'L' ? -.05 : .05, f = one ? .03 : .018; v.x += Math.sin(y) * f + Math.cos(y) * one; v.z += Math.cos(y) * f - Math.sin(y) * one; v.y += one ? .085 : -.035 * m.size; /* before two paws, on top of one */ m.position.lerp(v, clamp((u - t0) / .25, .15, 1)); m.rotation.order = 'YXZ'; m.rotation.set(-tip * 1.1, y, 0); }
  const nearHand = e => { const q = e.q; if (!q.s) return 'L'; const a = Math.sign((q.s * 3) * Math.cos(q.r)); return q.win ? 'L' : a > 0 ? 'L' : 'R'; };
  // out of the window: a place in the land that the eyes follow for a moment, then they jump to the next one; the deer and the cranes come first
  const outside = (e, v) => { const q = e.q, k = api.step?.photo, A_ = k && z.aims?.[k]; if (A_ && (A_[2] || k === 'deer') && q.s <= 0) return v.copy(A_[1]); const t = api.T() * .45 + (e.b.pre === 'A' ? 0 : .37), f = t % 1, s = q.s || -1; if (!o.rock) return v.set(s * 5, 1.3 + .4 * Math.sin(Math.floor(t) * 2.1), e.at.z + 5 * Math.sin(Math.floor(t) * 1.7)).add(OFF); return v.set(s * 9, .9 + .5 * Math.sin(Math.floor(t) * 3.1), e.at.z - 3.5 + f * 8).add(OFF); };
  function eyes(e, i) { const S = e.b.sit, o_ = E[1 - i]; if (!S) return; const t = api.T() * .11 + i * .43, f = t % 1; if (f < .46 && o_.b.sit) { S.look = GAZE[i].copy(o_.b.root.position); S.look.y += .95 * o_.b.scale; } else S.look = outside(e, GAZE[i]); }

  // ---- the lens: a place across the aisle from which both can be seen, the window between them. A finger turns it round them ----
  function aimCam(fresh) {
    const P = on, q = P.q, port = innerWidth < innerHeight, asp = innerWidth / innerHeight, s = q.s; let C, wide; if (q.wide) { C = v3.set(q.x - .10, q.y + .52, q.z); wide = 1.0; } else if (P.side) { C = v3.set(q.x + (q.win ? -.05 : 0), q.y + .60, q.win ? q.z : q.z); wide = .80; } else { C = v3.set(s * 1.12, q.y + .60, q.mid); wide = 1.02; }
    if (P.yaw === null) { const base = q.wide ? -PI / 2 : q.win ? 0 : -s * PI / 2, L = q.wide ? [.50, .25, 0, -.45] : q.win ? (P.e > 0 ? [-.14, .22, PI + .14, PI - .22, .5, PI - .5] : [PI + .14, PI - .22, -.14, .22, PI - .5, .5]) : P.side ? [.7, .5, .9, .3].map(d => d * s * Math.cos(q.r)) : [-.20, .20, -.38, .38, 0, .6, -.6]; let best = 1e9; for (const d of L) { place_(C, base + d, .17, wide, asp, eye); let c = Math.abs(L.indexOf(d)) * .1 + Math.max(0, 1.9 - Math.hypot(eye.x - C.x, eye.z - C.z)); for (const p of people()) { const e = pz(p), h = Math.hypot(e.x - eye.x, e.z - eye.z); if (h < .9) c += 1.2 - h; const dx = C.x - eye.x, dz = C.z - eye.z, L2 = dx * dx + dz * dz, k = ((e.x - eye.x) * dx + (e.z - eye.z) * dz) / L2; if (k > .05 && k < .75 && Math.hypot(e.x - eye.x - dx * k, e.z - eye.z - dz * k) < .35) c += .8; } if (c < best) { best = c; P.yaw = base + d; } } }
    if (fresh) { api.yaw = P.yaw; look0 = 0; } return [C, wide, asp];
  }
  function place_(C, yaw, pit, wide, asp, o_) { const q = on.q, cp = Math.cos(pit), dx = Math.sin(yaw) * cp, dy = Math.sin(pit), dz = Math.cos(yaw) * cp; let d = q.wide ? 3.3 : 2.75; if (!q.wide) { const lim = 1.46; if (dx > .02) d = Math.min(d, (lim - C.x) / dx); if (dx < -.02) d = Math.min(d, (-lim - C.x) / dx); d = Math.max(d, .9); } o_.set(C.x + dx * d, C.y + dy * d, C.z + dz * d); if (!q.wide) { o_.x = clamp(o_.x, -1.46, 1.46); o_.y = clamp(o_.y, 1.40, 2.2); const c = CAR(o_.z, C.z); o_.z = c; } else o_.y = Math.max(.7, o_.y); return clamp(2 * Math.atan(wide / asp / Math.max(.8, Math.hypot(o_.x - C.x, o_.z - C.z))) * 180 / PI, asp < 1 ? 36 : 45, 78); }
  const CAR = (y, c) => { const m = Math.round(c / 20) * 20; return clamp(y, m - 8.9, m + 8.9); };
  function camera(dt) {
    const c = api.camera, [C, wide, asp] = aimCam(false), P = on, sat = E[0].ph === 'sit' || E[1].ph === 'sit'; let fov; c.rotation.order = 'YXZ';
    if (out) { const e = E.find(k => k.b === api.act), b = e.b, q = e.q, A_ = b.pre === 'A'; api.pitch = clamp(api.pitch, -.5, .55); if (q.s && !q.win) { const base = -q.s * PI / 2, d = wrap(api.yaw - base); api.yaw = base + clamp(d, -1.25, 1.25); } const s = q.s || -1; eye.set(b.l.x + (q.win ? -.24 : q.s ? s * .06 : -.42), q.y + (A_ ? 1.0 : .58), q.kind === 'table' ? b.l.z + (q.mid - b.l.z) * .62 : b.l.z); /* leaning over to the glass */ to.set(eye.x - Math.sin(api.yaw) * Math.cos(api.pitch), eye.y - Math.sin(api.pitch), eye.z - Math.cos(api.yaw) * Math.cos(api.pitch)); fov = asp < 1 ? 66 : 52; }
    else { const d = clamp(wrap(api.yaw - P.yaw), -1.1, 1.1); api.yaw = P.yaw + d; api.pitch = clamp(api.pitch, .02, .62); fov = place_(C, api.yaw, api.pitch, wide, asp, eye); to.copy(C); to.y -= asp < 1 ? .06 : -.13; }
    eye.add(OFF); to.add(OFF); mixK = Math.min(1, mixK + dt * 1.15); const k = smooth(mixK); if (k < 1) { eye.lerpVectors(fromP, eye, k); to.lerpVectors(fromL, to, k); } c.position.copy(eye); c.up.set(0, 1, 0); c.lookAt(to); api.camP.copy(eye); api.look.copy(to); const g_ = c.fov + (fov - c.fov) * Math.min(1, dt * (k < 1 ? 4 : 9)); if (Math.abs(g_ - c.fov) > .02) { c.fov = g_; c.updateProjectionMatrix(); }
    for (const e of E) e.b.root.visible = !(out && e.b === api.act && k > .72) && Math.hypot(eye.x - e.b.root.position.x, eye.z - e.b.root.position.z) > .42 * e.b.scale; for (const p of people()) { const q = pz(p), h = Math.hypot(q.x + OFF.x - eye.x, q.z + OFF.z - eye.z), a = h < (hid.has(p) ? .95 : .8); if (a && !hid.has(p)) { hid.add(p); p.aside = true; } else if (!a && hid.has(p)) { hid.delete(p); p.aside = false; } }
  }
  function hud() { const sat = E.some(e => e.b === api.act && e.ph === 'sit'), p = $('pr'), n = $('bn'), t = (api.touch ? '' : 'E  ') + 'Stand up', u = (api.touch ? '' : 'V  ') + (out ? 'Sit back' : 'Look out'), show = !!on && api.mode === 'play' && E.some(e => e.ph === 'sit' || e.ph === 'up') && !E.some(e => e.ph === 'down'); if (p.hidden === show) p.hidden = !show; if (show && p.textContent !== t) p.textContent = t; const b = show && sat; if (n.hidden === b) n.hidden = !b; if (b) { if (n.textContent !== u) n.textContent = u; n.onpointerdown = e => { e.preventDefault(); e.stopPropagation(); peep(); }; n.onclick = e => { if (e.detail === 0) peep(); }; } const way = $('way'); if (on && !way.hidden) way.hidden = true; }
  function peep() { if (!on || api.mode !== 'play') return; out = !out; mixK = 0; fromP.copy(api.camera.position); fromL.copy(api.look); api.play('ui'); const q = E.find(e => e.b === api.act).q; if (out) { const k = api.step?.photo, A_ = k && z.aims?.[k], e = E.find(e => e.b === api.act), x = A_ ? A_[1].x - OFF.x - e.at.x : 0, y = A_ ? A_[1].z - OFF.z - e.at.z : 0; api.yaw = A_ && q.s < 0 ? Math.atan2(-x, -y) : -(q.s || -1) * PI / 2 + (q.win || !q.s ? 0 : (q.r === 0 ? -1 : 1) * -q.s * .12); api.pitch = .06; } else { api.yaw = on.yaw; api.pitch = .17; } hud(); }
  addEventListener('keydown', e => { if (e.code === 'KeyV' && !e.repeat && on && api?.zone === z) peep(); });

  // ---- called by the place ----
  let quietT = 0, offer = null; const SIT = { say: () => 'Sit down', run: a => { const q = offer; if (q) begin(q, a); } };
  z.thing = l => { const q = old?.(l); if (q) return q; if (!api || on) return null; const b = api.act, sp = Math.hypot(b.vel.x, b.vel.z); if (sp > (offer ? 1.6 : .7) || !b.ground) { offer = null; return null; } let best = null, d = 1e9; const fx = Math.sin(b.root.rotation.y), fz = Math.cos(b.root.rotation.y); for (const s of seats) { const ax = s.x - l.x, az = s.z - l.z; if (Math.abs(az) > (s.wide ? 1.35 : .62) || Math.abs(ax) > (s.wide ? 1.5 : 1.75) || s.gate === 'front' && l.x > s.x - .1) continue; const h = Math.hypot(ax, az), k = h - .55 * (ax * fx + az * fz) / h - (s === offer ? .22 : 0); if (k < d && !taken(s)) { d = k; best = s; } } offer = best; return best ? SIT : null; };
  z.resting = () => !!on; z.getUp = a => rise(a);
  z.after = after && (async (s, a) => { if (on) rise(a, true); return after(s, a); });
  // somebody else has moved the bears (another chapter, the menu): let go of them where they are
  const lost = () => { for (const e of E) if (e.b.sit) unseat(e.b); stow(api.big, null); on = null; out = false; if (driver === S_) driver = null; for (const p of hid) p.aside = false; hid.clear(); $('bn').hidden = true; props(); for (const H of HANDS) H[0] = 0; ev = null; };
  const S_ = {
    lost,
    seats, taken, get on() { return on; }, get offer() { return offer; }, get list() { return E; }, get looking() { return out; }, begin, rise, peep, event: k => { ev = k; evT = 0; last = k; },
    // one frame. true: it was handled here
    play(dt, a) {
      api = a; if (driver && driver !== S_) driver.lost(); if (!on) { if (o.home) { const y = api.camera.position.z - OFF.z, near = Math.abs(y - mugs[0].home.z) < 6.5; if (mugs[0].visible !== near) for (const m of mugs) m.visible = near; } return false; } /* nobody sees two mugs from the next car */ if (E.some(e => e.last && (e.last.distanceTo(e.b.l) > .3 || !e.b.sit && e.ph === 'sit'))) { lost(); return false; } driver = S_; const I_ = api.inp;
      if (api.mode === 'photo') { nothing(); const e = E.find(k => k.b === api.act), q = e.q; if (q.s > 0 || E.some(k => k.ph !== 'sit')) { rise(api, true); api.place(); return false; } // the animals run on the other side: up, and to the window
        const h = q.y + (e.b.pre === 'A' ? 1.06 : .62) - (e.b.pre === 'A' ? 1.62 : 1.05); z.hold = l => { const k = E.find(n => n.b.l === l); if (!k) return; l.copy(k.at); if (k === e) { l.y = h; l.x -= .22; } }; z.ground = () => -9; for (const k of E) { k.b.vel.set(0, 0, 0); k.b.sit.beat = api.T(); } a.walk(dt, true); z.hold = z.ground = undefined; for (const k of E) { k.b.l.copy(k.at); k.b.ground = true; } fromP.copy(api.camera.position); fromL.copy(api.camera.getWorldDirection(v)).add(fromP); mixK = 0; was = 1; for (const e of E) { e.last = (e.last || new V3()).copy(e.b.l); } return true; }
      if (was) { was = 0; api.yaw = on.yaw; api.pitch = .17; for (const e of E) e.b.root.rotation.y = e.b.yaw = e.q.r; }
      if (api.mode === 'play' && (Math.hypot(I_.x, I_.z) > .35 || I_.jump) && !E.some(e => e.ph === 'down')) { I_.jump = false; rise(api); if (!on) return false; } I_.jump = false;
      sitT += dt; for (const e of E) step(e, dt); if (E.every(e => e.ph === 'off')) { api.place(); done(); return false; }
      const calm = E.every(e => e.ph === 'sit'); if (calm && !on.cups) { on.cups = 1; setCups(); }
      for (const [i, e] of E.entries()) if (e.b.sit) { e.b.sit.beat = api.T(); e.b.sit.rock = o.rock ? Math.min(1, (z.train?.v || 0) / 8) : 0; if (e.ph === 'sit') eyes(e, i); }
      api.place(); if (calm) { if (!ev) { if ((idle -= dt) < 0) { ev = pick(); evT = 0; last = ev; } } else { evT += dt; play_[ev](evT); if (evT > LONG[ev]) { nothing(); setCups(); for (const e of E) e.at0 = null; idle = 3 + Math.random() * 5; } } api.place(); } else if (ev) { nothing(); for (const e of E) e.at0 = null; }
      big_(dt); if (ev && calm) { const m = ev; if (m === 'sip' || m === 'cub' || m === 'share') play_[m](evT); }
      camera(dt); w.update(dt, api.T(), api.act.root.position); w.setTime(api.S.clock / 60); api.clock(); w.stir = .5; hud(); for (const e of E) e.last = (e.last || new V3()).copy(e.b.l); return true;
    },
    // for the scenes: both on their seats at once, no controls. P: { A: [seat, lx], B: [seat, lx] }
    put(a, P, side = false) { api = a; if (on) rise(a, true); E.length = 0; on = { q: P.A[0], at: { A: P.A[0], B: P.B[0] }, lx: { A: P.A[1] || 0, B: P.B[1] || 0 }, side, e: 1, yaw: 0 }; for (const b of [a.big, a.cub]) { const e = make(b, on); e.ph = 'sit'; b.l.copy(e.at); b.vel.set(0, 0, 0); b.ground = true; b.job = b.jw = b.wave = 0; b.yaw = b.root.rotation.y = e.q.r; b.sit = null; const S = pose(e); S.k = 1; E.push(e); } on.pack = packPlace(on.at.A); stow(a.big, on.pack, 1); setCups(); on.cups = 1; a.place(); },
    scene(dt, name, u) { if (!on) return; for (const [i, e] of E.entries()) { e.b.sit.beat = api.T(); e.b.sit.rock = 1; eyes(e, i); e.b.l.copy(e.at); e.b.root.rotation.y = e.b.yaw = e.q.r; if (name !== 'nose') e.b.sit.kind = e.q.kind; } if (name) play_[name](u); api.place(); big_(dt); if (name === 'sip' || name === 'cub' || name === 'share') play_[name](u); },
    both: name => play_[name], leave(a) { if (on) rise(a, true); }, eyes, find: (car, s, y) => seats.find(q => q.car === car && q.s === s && Math.abs(q.z - y) < .1),
  }; let was = 0; const big_ = dt => { api.big.animate(dt, api.T()); api.cub.animate(dt, api.T()); };
  props(); z.sits = S_; return S_;
}
