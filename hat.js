// Middle Bear's winter hat, white. It sits on the joint "strap" of the head, in the units of the bear's model (head: x +-.38, z -.24 .. .25, top at .58, brows at .42, coat .06 thick).
import * as THREE from 'three';
const PI2 = Math.PI * 2, sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
// a surface round the head: f(u, a) -> [x, y, z], n steps round, m steps up. fur: covered with the shells of the coat, colour c
function round(n, m, f, name, colour, rough = .95) {
  const P = [], I = [], v = [0, 0, 0]; for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) P.push(...f(j / m, i / n * PI2)); for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i, b = a + n + 1; I.push(a, b, a + 1, a + 1, b, b + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); const N = g.attributes.normal; // one normal on both sides of the seam
  for (let j = 0; j <= m; j++) { const a = j * (n + 1), b = a + n; v[0] = N.getX(a) + N.getX(b); v[1] = N.getY(a) + N.getY(b); v[2] = N.getZ(a) + N.getZ(b); const l = Math.hypot(...v) || 1; for (const q of [a, b]) N.setXYZ(q, v[0] / l, v[1] / l, v[2] / l); }
  if (name !== 'fur') { // for a few steps away: every second corner round the crown, with the light of the fine knit
    const si = n > m * 5 ? 1 : 2, sj = 1, nn = n / si, mm = m / sj, L = new THREE.BufferGeometry(), Q = [], M = [], K = []; for (let j = 0; j <= mm; j++) for (let i = 0; i <= nn; i++) { const a = j * sj * (n + 1) + i * si; Q.push(P[a * 3], P[a * 3 + 1], P[a * 3 + 2]); M.push(N.getX(a), N.getY(a), N.getZ(a)); } for (let j = 0; j < mm; j++) for (let i = 0; i < nn; i++) { const a = j * (nn + 1) + i, b = a + nn + 1; K.push(a, b, a + 1, a + 1, b, b + 1); }
    L.setAttribute('position', new THREE.Float32BufferAttribute(Q, 3)); L.setAttribute('normal', new THREE.Float32BufferAttribute(M, 3)); L.setIndex(K); g.userData.lite = L; }
  return new THREE.Mesh(name === 'fur' ? white(g) : g, new THREE.MeshStandardMaterial({ name, color: colour, roughness: rough, vertexColors: name === 'fur' }));
}
const white = g => { const n = g.attributes.position.count, c = new Float32Array(n * 3).fill(1.0); for (let i = 0; i < n * 3; i += 3) { c[i + 1] = .985; c[i + 2] = .955; } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g; };
const ball = (r, x, y, z, sy = 1) => { const o = new THREE.Mesh(white(new THREE.IcosahedronGeometry(r, 3)), new THREE.MeshStandardMaterial({ name: 'fur', vertexColors: true, roughness: 1 })); o.name = 'bobble'; o.scale.y = sy; o.position.set(x, y, z); return o; };
export function woolHat(body, pre) {
  const head = body.getObjectByName(pre + '_head'); for (const k of ['_mask', '_strap']) { const o = body.getObjectByName(pre + k), q = new THREE.Object3D(); q.name = o.name; q.position.copy(o.position); head.remove(o); head.add(q); }
  const s = body.getObjectByName(pre + '_strap'), g = new THREE.Group(); g.name = pre + '_wool'; s.add(g); const Y0 = s.position.y;
  // a soft knitted hat with cables, worn on the back of the head, the forehead free, a big bobble
    const T = .52, tilt = z => T * z, foot = .335 - Y0, C = -.045, RX = .365, RZ = .315, H = .43;
    const cable = (a, y) => { const n = 9, w = a / PI2 * n, f = (w - Math.floor(w)) * 2 - 1, v = y * 34, d = Math.sin(v) * .36, one = Math.max(0, 1 - ((f - d) / .36) ** 2), two = Math.max(0, 1 - ((f + d) / .36) ** 2), o = Math.cos(v) > 0; return Math.max(one * (o ? 1 : .72), two * (o ? .72 : 1), Math.abs(f) > .86 ? .55 : .16 + .1 * Math.sin(y * 150)); };
    const crown = round(198, 54, (u, a) => { const t = u * Math.PI * .5, e = sm(.62, 1, u), k = Math.pow(Math.cos(t), .70) * (1 + .035 * Math.sin(u * Math.PI)), y = H * Math.sin(t), w = 1 + .058 * (cable(a, u) - .4) * (1 - e * .75) + .018 * Math.sin(u * 7 + Math.sin(a * 2 + .6) * 1.3) * sm(.1, .4, u) * (1 - e), x = Math.cos(a) * RX * k * w, z = Math.sin(a) * RZ * k * w; return [x, foot + .03 + y + tilt(z), C + z - .15 * u ** 1.6]; }, 'charmwhite', '#f6f2ea');
    const cuff = round(168, 12, (u, a) => { const t = u * PI2, rib = Math.pow(Math.abs(Math.sin(a * 21)), .6), out = Math.cos(t), up = Math.sin(t), r = (.020 + .014 * rib) * Math.max(-.3, out) + .004, x = Math.cos(a) * (RX + r), z = Math.sin(a) * (RZ + r); return [x, foot + .045 + Math.sign(up) * Math.pow(Math.abs(up), .7) * .058 + tilt(z), C + z]; }, 'charmwhite', '#fdfbf5');
    g.add(crown, cuff, ball(.105, 0, foot + H + .10, C - .18));
}
// Big Bear's hat from below: a leather band along the edge and a lining over the head, so that nobody looks through the crown. Seen from inside only.
export function lining(body) {
  const hat = body.getObjectByName('A_hat'); if (!hat) return; const n = 40, make = (rows, name, colour, rough) => { const P = [], I = []; for (const [r, y] of rows) for (let i = 0; i < n; i++) { const a = i / n * PI2, x = Math.cos(a) * .180, z = Math.sin(a) * .184; P.push(x * r, .010 - .100 * z * r + y, z * r - .001); } for (let j = 0; j + 1 < rows.length; j++) for (let i = 0; i < n; i++) { const a = j * n + i, b = j * n + (i + 1) % n; I.push(a, b, a + n, b, b + n, a + n); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); const o = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ name, color: colour, roughness: rough })); hat.add(o); };
  make([[1.004, -.004], [.985, .014], [.980, .044], [.965, .048]], 'hatband', '#4a2f1c', .62); make([[.975, .040], [.950, .085], [.84, .125], [.55, .150], [.02, .158]], 'hatlining', '#5b4a30', .95);
}
