import * as THREE from 'three';
import { reachTo } from './act.js';
// The two bears together, and water in their fur.
// Water: bear.wet (0..1) flattens and darkens the coat (a uniform in actors.js); wet bears drip, and shake themselves as soon as they stand still.
// Together: when nobody touches the controls they lift, share, lean or dance. The player's bear never leaves its place, any input ends it at once.
const V3 = THREE.Vector3, PI = Math.PI, clamp = (v, a, b) => v < a ? a : v > b ? b : v, smooth = k => k * k * (3 - 2 * k), mix = (a, b, k) => a + (b - a) * k, ramp = (t, a, b) => smooth(clamp((t - a) / (b - a), 0, 1));
const set = (o, x, y, z, w) => { const r = o.rotation; r.x += (x - r.x) * w; r.y += (y - r.y) * w; r.z += (z - r.z) * w; };
const LONG = { tug: 6.4, lift: 7.5, snack: 7, pat: 4.6, hat: 4.8, lean: 60, dance: 60 };
const _w = new THREE.Vector3(), reach = (b, n, w, x, y, z) => { if (w > .004) reachTo(b, n, _w.set(x, y, z), w, { r: .02, face: .9 }); }; // the paw lies on a place in the world

export function installDuo({ scene, big, cub, free, play }) {
  const CREAM = new THREE.Color('#f7f1e6'), DOUGH = new THREE.Color('#e3d5bd'), MEAT = new THREE.Color('#8a5638');
  // ---- drops: one draw call, their flight is worked out in the shader ----
  const N = 240, g = new THREE.BufferGeometry(), at = new THREE.BufferAttribute(new Float32Array(N * 3), 3), vel = new THREE.BufferAttribute(new Float32Array(N * 3), 3), info = new THREE.BufferAttribute(new Float32Array(N * 3).fill(-99), 3), U = { t: { value: 0 }, h: { value: 600 } };
  for (const [k, a] of [['position', at], ['vel', vel], ['info', info]]) { a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a); }
  const drops = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: U, vertexShader: 'attribute vec3 vel,info;uniform float t,h;varying float a;void main(){float k=t-info.x;a=k<0.||k>info.y?0.:1.-.5*k/info.y;vec4 q=viewMatrix*vec4(position+vel*k-vec3(0.,4.9*k*k,0.),1.);gl_Position=a>0.?projectionMatrix*q:vec4(2.,2.,2.,1.);gl_PointSize=max(1.5,h*projectionMatrix[1][1]*.5*info.z/max(.3,-q.z));}',
    fragmentShader: 'varying float a;void main(){vec2 p=gl_PointCoord-.5;float d=length(p);if(d>.5)discard;float s=smoothstep(.22,.0,length(p-vec2(-.12,-.14)));gl_FragColor=vec4(mix(vec3(.62,.80,.90),vec3(1.),s+smoothstep(.3,.5,d)*.35),(.62+.38*s)*a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' }));
  drops.frustumCulled = false; drops.visible = false; drops.layers.set(1); drops.renderOrder = 5; drops.userData.live = true; scene.add(drops); drops.onBeforeRender = r => { U.h.value = r.domElement.height; };
  let di = 0, last = -9; const drop = (x, y, z, vx, vy, vz, life, size) => { di = (di + 1) % N; at.setXYZ(di, x, y, z); vel.setXYZ(di, vx, vy, vz); info.setXYZ(di, U.t.value, life, size); at.needsUpdate = vel.needsUpdate = info.needsUpdate = true; last = U.t.value; };
  const rnd = (a, b) => a + Math.random() * (b - a);
  function water(b, dt, dry) {
    const u = b.uWet; if (b.wet <= 0) { u.value = 0; return; } if (dry) { u.value = 0; return; } b.wet = Math.max(0, b.wet - dt / 48); u.value = smooth(Math.min(1, b.wet * 1.15)); const s = b.scale, p = b.root.position, shake = b.job === 5 ? b.jw * Math.exp(-b.jt * 1.1) : 0; b.drip = (b.drip || 0) + dt * (b.wet * b.wet * 12 + shake * 170); let n = Math.min(8, b.drip | 0); b.drip -= n;
    while (n-- > 0) { const a = rnd(0, 6.283), c = Math.cos(a), q = Math.sin(a), y = rnd(.35, 1.5) * s; if (shake > .06) { const v = rnd(1.2, 3) * (.6 + .4 * s) * shake + .4; drop(p.x + c * .3 * s, p.y + y, p.z + q * .3 * s, c * v, rnd(.4, 2.2) * shake, q * v, .55 + .25 * s, rnd(.03, .075)); } else drop(p.x + c * .33 * s, p.y + y * .7, p.z + q * .33 * s, c * .12, -.1, q * .12, Math.sqrt(y * .7 / 4.9), rnd(.024, .042)); }
    if (shake > .25 && !b.spray) { b.spray = true; play('splash', .35); } if (b.job !== 5) b.spray = false; else if (b.jt > .5 && b.wet > .34) b.wet -= dt * .5; // most of the water goes in one good shake
  }
  const soak = (v = 1) => { for (const b of [big, cub]) { b.wet = Math.max(b.wet, v); b.due = true; b.wait = b === big ? .7 : 1.15; } };

  // ---- the snack: a steamed bun with meat, broken in two, warm from the kiosk. One draw call each ----
  const bun = (r, half) => { // half: -1, 1 one side of it with the filling, 0 all of it
    const q = new THREE.SphereGeometry(r, 22, 14).toNonIndexed(), p = q.attributes.position, c = new Float32Array(p.count * 3), k = new THREE.Color(); q.deleteAttribute('uv'); for (let i = 0; i < p.count; i++) { let x = p.getX(i), y = p.getY(i), z = p.getZ(i); const top = Math.max(0, y / r), a = Math.atan2(z, x), pl = Math.pow(top, 3) * (1 - Math.pow(top, 14)) * Math.sin(a * 11 + top * 2.6) * .06; k.copy(CREAM).lerp(DOUGH, clamp(Math.pow(top, 6) * .7 - pl * 5 + Math.max(0, -y / r) * .5, 0, 1)); y = y < -r * .45 ? -r * .45 : y * (.86 + pl); x *= 1 + pl * .4; z *= 1 + pl * .4;
      if (half && x * half < 0) { const e = Math.hypot(y - r * .12, z) / r; k.copy(e < .52 ? MEAT : CREAM).multiplyScalar(e < .52 ? .82 + .36 * Math.abs(Math.sin(y * 190 + z * 260)) : 1); x = half * r * .03 * Math.sin(y * 70 + z * 90); } p.setXYZ(i, x, y, z); k.toArray(c, i * 3); } q.setAttribute('color', new THREE.BufferAttribute(c, 3)); if (half < 0) q.rotateY(PI); q.computeVertexNormals(); return q; };
  const fruit = new THREE.MeshLambertMaterial({ vertexColors: true }), S = [[.125, 0], [.125, -1], [.105, 1]].map(([r, h]) => { const m = new THREE.Mesh(bun(r, h), fruit); m.visible = false; m.layers.set(1); m.userData.live = true; scene.add(m); return m; });
  const hide = () => { for (const m of S) m.visible = false; };

  let turn_ = Math.random() * 3 | 0, ga = 0, gw = 4, gk = 0, gs = 0; // small looks between the two on the way
  let kind = null, k = 0, w = 0, wait = 5, lead = null, follow = null, tx = 0, tz = 0, ty = 0, yaw = 0, come = 0, turnN = 0, up = 0; const way = [0, 0, 0], AT = new V3(), rest = {};
  const begin = (what, act, fol, at) => { // where the other bear has to stand, seen from the player's bear
    const a = act.l; yaw = at ? Math.atan2(at.x, at.z) : act.root.rotation.y; let f = 0, r = 0; const B = act === big; if (what === 'lift' && big.roof < 2.6) what = 'tug'; /* no room over his head in a railway car: she pulls at his arm and shows him */ if (what === 'lift') f = B ? .62 : -.62; else if (what === 'tug') r = B ? .52 : -.52; else r = what === 'pat' || what === 'hat' ? (B ? .70 : -.70) : what === 'lean' ? (B ? .74 : -.74) : what === 'dance' ? .94 : .88; /* side by side as the camera sees them */
    for (const s of what === 'lift' ? [1] : [1, -1]) { const x = a.x + Math.sin(yaw) * f - Math.cos(yaw) * r * s, z = a.z + Math.cos(yaw) * f + Math.sin(yaw) * r * s; if (!free(x, z, a.y)) continue; tx = x; tz = z; kind = what; k = 0; w = 0; come = 1.6; lead = act; follow = fol; ty = s; if (what === 'dance') yaw = Math.atan2(x - a.x, z - a.z); act.yaw = yaw; act.job = fol.job = 0; act.jw = fol.jw = 0; return true; }
    if (what === 'snack') for (const s of [-1, 1]) { const x = a.x + Math.sin(yaw) * .84 * s, z = a.z + Math.cos(yaw) * .84 * s; if (!free(x, z, a.y)) continue; tx = x; tz = z; kind = what; k = w = 0; come = 1.6; lead = act; follow = fol; ty = 1; act.yaw = yaw; act.job = fol.job = act.jw = fol.jw = 0; return true; } /* in the aisle: one behind the other, then face to face */
    return false;
  };
  const end = now => { if (!kind) return; if (kind === 'lift' && up > .15) { cub.l.y += up; cub.vel.y = 0; cub.ground = false; } hide(); up = 0; kind = null; wait = now ? 6 + Math.random() * 3 : 9 + Math.random() * 6; big.pair = cub.pair = null; };

  // called after both bears have been animated. pick: what fits here, or null. at: direction of what there is to see
  function tick(dt, t, still, act, fol, pick, dry) {
    U.t.value = t; water(big, dt, dry); water(cub, dt, dry); drops.visible = t - last < 1.2;
    glance(dt, act, fol); if (!still) { end(true); if (wait < 4) wait = 4; return; }
    if (!kind) { if (act.job || fol.job || big.wet > .4 || big.wave > 0 || cub.wave > 0 || big.eat > 0 || big.five > 0 || !big.ground || !cub.ground) return; wait -= dt; if (wait > 0) return; const q = pick(AT); wait = 3; if (q === 'lift' || q === 'snack') { turn_++; if (turn_ % 3) { const g = turn_ % 3 === 1 && cub.hat?.visible !== false ? 'hat' : 'pat'; if (begin(g, act, fol, null)) return; } } if (q) begin(q, act, fol, q === 'lift' || q === 'lean' ? (AT.lengthSq() ? AT : null) : null); return; }
    if (!big.pair) { const d = Math.hypot(tx - follow.l.x, tz - follow.l.z); come -= dt; if (d > .16 && come > 0) return; if (d > .8) return end(false); big.pair = cub.pair = kind; follow.vel.set(0, 0, 0); play('ui', .4); }
    k += dt; const T = LONG[kind], out = clamp((T - k) / .5, 0, 1); w = smooth(clamp(k / .45, 0, 1)) * smooth(out); if (k > T) return end(false); POSE[kind](t, k, w, dt);
  }
  // while they walk or stand: now and then she looks up at him, and a moment later he looks down at her; sometimes only one of them
  function glance(dt, act, fol) {
    const dx = cub.l.x - big.l.x, dz = cub.l.z - big.l.z, d = Math.hypot(dx, dz), ok = !kind && !big.sit && !cub.sit && !big.lying && !cub.lying && big.root.visible && cub.root.visible && big.ground && cub.ground && d < 2.4 && !(big.wave > 0 || cub.wave > 0 || big.eat > 0 || big.five > 0);
    if (!gs) { if (ok && (gw -= dt) < 0) { gs = 1 + (Math.random() * 3 | 0); gk = 0; } } else { gk += dt; if (gk > 2.9 || !ok && gk < 2.3) { if (gk < 2.3) gk = 2.3; else if (gk > 2.9) { gs = 0; gw = 6 + Math.random() * 9; } } }
    if (!gs) return; const w = (b, o, a, e) => { let y = Math.atan2(o.l.x - b.l.x, o.l.z - b.l.z) - b.root.rotation.y; y = Math.atan2(Math.sin(y), Math.cos(y)); if (Math.abs(y) > 2) return; const k_ = ramp(gk, a, a + .35) * (1 - ramp(gk, e, e + .4)), h = Math.atan2(o.l.y + 1.25 * o.scale - b.l.y - 1.25 * b.scale, Math.max(.6, d)); set(b.p.head, -h * .9, clamp(y, -.95, .95), b === cub ? .06 * Math.sin(gk * 6) : 0, k_); };
    if (gs !== 2) w(cub, big, 0, 1.9); if (gs !== 3) w(big, cub, gs === 2 ? 0 : .55, 2.3);
  }
  const A = big.p, C = cub.p, s = big.scale, c = cub.scale, face = (b, y) => { b.yaw = y; };
  // move the shown bear, not the bear itself: b.l stays where it is
  const show = (b, x, y, z, w) => { const p = b.root.position; p.x += (x - p.x) * w; p.y += (y - p.y) * w; p.z += (z - p.z) * w; };
  const sit = (b, w) => { b.rig.position.y -= .37 * b.scale * w; set(b.p.legL, -1.46, .24, .02, w); set(b.p.legR, -1.46, -.24, -.02, w); };
  const POSE = {
    tug(t, k, w) { // look! There! He bends down to her, looks along her paw, and leaves his arm round her
      face(big, yaw); face(cub, yaw); const h = ty, d = h > 0 ? 1 : -1, near = d > 0 ? A.armR : A.armL, inn = d > 0 ? C.armL : C.armR, outer = d > 0 ? C.armR : C.armL, a = ramp(k, .1, .5) * (1 - ramp(k, 2.0, 2.4)), pull = Math.max(0, Math.sin(k * 8.5)) * a, pt = ramp(k, 1.4, 1.9) * (1 - ramp(k, 4.6, 5.1)), bend = ramp(k, 1.7, 2.4) * (1 - ramp(k, 5.6, 6.2)), arm = ramp(k, 2.4, 3.0);
      set(near, -.10 - .30 * pull, 0, -d * (.36 + .10 * pull), a * w); set(near, .20, 0, -d * .62, arm * w); big.rig.rotation.z += d * (.05 * a + .09 * pull + .10 * bend) * w; big.rig.rotation.x += .20 * bend * w; set(A.head, mix(.28, -.02, bend), -d * .75 * a * (1 - bend) - d * .10 * bend, d * .12 * bend, w); cub.rig.rotation.z += d * .16 * pull * w; cub.rig.position.y += .06 * pull * c * w; set(inn, -1.7 - .25 * pull, 0, d * .35, a * w); set(outer, -1.55, 0, -d * .22, pt * w); set(C.head, mix(-.42, -.06, Math.max(pt, bend)), d * .55 * a * (1 - pt), -d * .10 * bend, w); cub.rig.rotation.z -= d * .10 * arm * w; if (k > .3 && k < .34) play('growl', 2);
    },
    lift(t, k, w) { // bend down, up over the head, look round, down again
      face(big, yaw); face(cub, yaw); const u = ramp(k, .9, 1.7) * (1 - ramp(k, 6, 6.8)), bend = ramp(k, .25, .7) * (1 - ramp(k, .9, 1.5)) + ramp(k, 6, 6.6) * (1 - ramp(k, 6.8, 7.3)), g = w * Math.max(bend, u), sw = Math.sin(t * 1.5) * u, P = big.root.position, sy = Math.sin(yaw), cy = Math.cos(yaw);
      const a = mix(-.75, -2.62, u); set(A.armL, a, 0, -.16, g); set(A.armR, a, 0, .16, g); big.rig.rotation.x += (.42 * bend - .07 * u) * w; big.rig.position.y -= .10 * s * bend * w; set(A.head, mix(.35, -.42, u), sw * .1, 0, g); big.rig.rotation.z += sw * .035 * w;
      const f = mix(.60, .24, u), h = mix(0, 1.86 * s - .30 * c, u); show(cub, P.x + sy * f + cy * sw * .05, P.y + h, P.z + cy * f - sy * sw * .05, w * Math.max(ramp(k, .2, .8), u) * (1 - ramp(k, 6.9, 7.4))); up = h * w;
      if (u > .02) { const q = Math.sin(t * 2.3); set(C.legL, -.5 + q * .28, 0, .08, u * w); set(C.legR, -.5 - q * .28, 0, -.08, u * w); const pt = ramp(k, 2.3, 2.8) * (1 - ramp(k, 4.4, 4.9)); set(C.armR, mix(-.5, -1.75, pt), 0, mix(-.9, -.1, pt), u * w); set(C.armL, mix(-.5, -.3, pt), 0, .95, u * w); set(C.head, -.05, Math.sin(k * 1.25) * .75 * (1 - pt), 0, u * w); }
    },
    snack(t, k, w) { // one slice, broken in two, eaten together
      const act = lead, o = follow, d = Math.atan2(o.l.x - act.l.x, o.l.z - act.l.z); face(act, d); face(o, d + PI); const give = ramp(k, .5, .9) * (1 - ramp(k, 2.0, 2.4)), eat = ramp(k, 2.1, 2.5) * (1 - ramp(k, 5.6, 6)), chew = Math.sin(t * 13) * eat, hold = Math.max(give, eat, ramp(k, .3, .6) * (1 - ramp(k, 5.8, 6.2)));
      const pa = mix(-.95, -1.72, eat) + chew * .08, pb = mix(mix(-.6, -1.6, give), -1.72, eat) + chew * -.08; set(A.armL, pa, -.42 * eat, -.30, w * hold); set(A.armR, pa, .42 * eat, .30, w * hold); set(C.armL, pb, -.42 * eat, -.28, w * hold); set(C.armR, pb, .42 * eat, .28, w * hold); set(A.head, mix(.34, .10, eat) + chew * .07, 0, 0, w); set(C.head, mix(-.42, .06, eat) - chew * .07, 0, 0, w); big.rig.rotation.x += .16 * give * w; big.rig.scale.y *= 1 + chew * .006; cub.rig.position.y += Math.max(0, Math.sin(k * 7)) * .05 * give;
      const whole = k > .45 && k < 1.45, two = k >= 1.45 && k < 5.4, put = (m, b, f, y, r) => { const p = b.root.position, q = b.root.rotation.y; m.position.set(p.x + Math.sin(q) * f * b.scale, p.y + y * b.scale, p.z + Math.cos(q) * f * b.scale); m.rotation.set(0, q + PI / 2, r); m.scale.setScalar(k > 5 ? .55 : k > 4 ? .72 : k > 3 ? .87 : 1); };
      S[0].visible = whole; S[1].visible = S[2].visible = two; if (whole) put(S[0], big, .72, mix(.86, .78, give), 0); if (two) { put(S[1], big, mix(.72, .64, eat), mix(.82, 1.17, eat), .05); const j = ramp(k, 1.45, 1.8); put(S[2], cub, mix(.62, .56, eat), mix(1.05, 1.24, eat), -.05); S[2].position.lerp(S[1].position, 1 - j); }
      const pat = ramp(k, 5.7, 6) * (1 - ramp(k, 6.6, 7)); if (pat) { set(A.armR, -1.05 + Math.sin(t * 9) * .10, 0, .16, pat * w); big.rig.rotation.x += .20 * pat * w; set(C.head, .12 + Math.sin(t * 9) * .05, 0, 0, pat * w); }
    },
    pat(t, k, w) { // his paw on her hat, twice; she shuts up like a spring and comes up again
      face(big, yaw); face(cub, yaw); const d = ty * (lead === big ? 1 : 1), n = d > 0 ? 'R' : 'L', e = ramp(k, .35, .9) * (1 - ramp(k, 3.0, 3.6)), tap = Math.max(0, Math.sin((k - 1.0) * 6.2)) * ramp(k, 1.0, 1.1) * (1 - ramp(k, 2.6, 2.8)), up = ramp(k, .5, .9) * (1 - ramp(k, 3.6, 4.2)); big.rig.rotation.z += d * .10 * e * w; big.rig.rotation.x += .10 * e * w; set(A.head, .30, -d * .62, 0, e * w); set(C.head, -.34 + .30 * tap, d * .55, 0, up * w); cub.rig.scale.y *= 1 - .05 * tap * w; const p = cub.root.position; reach(big, n, e * w, p.x, p.y + 1.66 * c + .13 - .05 * tap, p.z); if (k > 3.1) { const q = ramp(k, 3.1, 3.4) * (1 - ramp(k, 4.0, 4.4)); cub.rig.position.y += Math.abs(Math.sin(k * 9)) * .05 * q * w; }
    },
    hat(t, k, w) { // her hat has slipped: he bends down and sets it straight with both paws, looks, nods
      face(big, yaw - ty * .9 * w); face(cub, yaw + ty * .9 * w); const e = ramp(k, .5, 1.0) * (1 - ramp(k, 2.7, 3.2)), r = Math.sin(clamp((k - 1.2) / 1.2, 0, 1) * PI * 4) * .10, see = ramp(k, 3.0, 3.3) * (1 - ramp(k, 4.0, 4.5)), y = big.root.rotation.y, p = cub.root.position; big.rig.rotation.x += .26 * e * w; set(A.head, .30 * e + (.16 + .16 * Math.sin(k * 9) * see) * see, 0, 0, Math.max(e, see) * w); set(C.head, -.20, r, 0, Math.max(e, see) * w); if (cub.hat) cub.hat.rotation.z += (.20 * (1 - ramp(k, 1.2, 2.3)) * ramp(k, 0, .3) + r * .5) * w; for (const n of [-1, 1]) reach(big, n > 0 ? 'L' : 'R', e * w, p.x + Math.cos(y) * n * .15, p.y + 1.55 * c, p.z - Math.sin(y) * n * .15);
    },
    lean(t, k, w) { // side by side on the floor, an arm round the small one, looking at the light
      face(big, yaw); face(cub, yaw); sit(big, w); sit(cub, w); const side = (lead === big ? 1 : 1) * ty, b = Math.sin(t * .9) * .015, n = ramp(k, .8, 1.8) * w, P = big.root.position, q = .74 - .04 * ramp(k, .5, 1.5), look = ramp(k, 5, 6) * (1 - ramp(k, 8, 9)) * (k < 9 ? 1 : 0);
      if (lead === big) show(cub, P.x - Math.cos(yaw) * q * side, cub.root.position.y, P.z + Math.sin(yaw) * q * side, w); else { const p = cub.root.position; show(big, p.x + Math.cos(yaw) * q * side, big.root.position.y, p.z - Math.sin(yaw) * q * side, w); }
      const near = side > 0 ? A.armR : A.armL, far = side > 0 ? A.armL : A.armR, h = side; big.rig.rotation.z += h * (.07 + b) * n; cub.rig.rotation.z -= h * (.24 + b) * n; set(near, .28, 0, -h * .62, n); set(far, -.62, 0, h * .22, n); set(A.head, -.04 + look * .22, -h * look * .62, h * .17, n); set(C.head, -.08 - look * .30, h * look * .8, -h * .16, n); set(side > 0 ? C.armL : C.armR, -.62, 0, h * .3, n);
    },
    dance(t, k, w) { // round each other, paws up, on the beat of the party
      const bt = t * 6.7 / 2, a = Math.sin(bt), hop = Math.abs(Math.sin(bt)), round = k * .55, mx = (lead.l.x + tx) / 2, mz = (lead.l.z + tz) / 2, P = lead.root.position, ox = P.x - lead.l.x, oz = P.z - lead.l.z, y = yaw + (lead === big ? PI : 0) + round, R = .50, spin = Math.floor(k / 7.5) !== Math.floor((k - 1.1) / 7.5) && k > 2 ? smooth((k % 7.5) / 1.1) * 2 * PI : 0, bar = Math.floor(k / 3.75) % 2;
      show(big, mx + ox + Math.sin(y) * R, big.root.position.y, mz + oz + Math.cos(y) * R, w); show(cub, mx + ox - Math.sin(y) * R, cub.root.position.y, mz + oz - Math.cos(y) * R, w); big.yaw = y + PI; cub.yaw = y; big.root.rotation.y = mix(big.root.rotation.y, big.root.rotation.y + Math.atan2(Math.sin(y + PI - big.root.rotation.y), Math.cos(y + PI - big.root.rotation.y)), w); const cy = y + spin; cub.root.rotation.y += Math.atan2(Math.sin(cy - cub.root.rotation.y), Math.cos(cy - cub.root.rotation.y)) * w;
      big.rig.position.y += hop * .045 * s * w; cub.rig.position.y += hop * .11 * c * w; big.rig.rotation.z += a * .10 * w; cub.rig.rotation.z -= a * .15 * w; set(big.p.legL, a > 0 ? -.35 * a : 0, 0, .04, w); set(big.p.legR, a < 0 ? .35 * a : 0, 0, -.04, w); set(cub.p.legL, a < 0 ? .5 * a : 0, 0, .04, w); set(cub.p.legR, a > 0 ? -.5 * a : 0, 0, -.04, w);
      if (bar || spin) { const e = a * .28; set(A.armL, -2.25 + e, 0, .30, w); set(A.armR, -2.25 - e, 0, -.30, w); set(C.armL, -2.5 - e, 0, .34, w); set(C.armR, -2.5 + e, 0, -.34, w); } else { set(A.armL, -.92 + a * .16, 0, -.14, w); set(A.armR, -.92 - a * .16, 0, .14, w); set(C.armL, -1.95 - a * .18, 0, -.10, w); set(C.armR, -1.95 + a * .18, 0, .10, w); }
      set(A.head, .16, 0, a * .12, w); set(C.head, -.26, 0, -a * .14, w);
    },
  };
  return { tick, soak, parts: [drops, ...S], stop: () => end(true), get on() { return kind; }, begin: (what, act, fol, at) => { end(true); return begin(what, act, fol, at); },
    lead() { if (!kind) return null; const dx = tx - follow.l.x, dz = tz - follow.l.z, d = Math.hypot(dx, dz); if (big.pair || d < .12) { way[0] = way[1] = way[2] = 0; return way; } way[0] = dx / d; way[1] = dz / d; way[2] = clamp(d * 4, .7, 2.6); return way; } };
}
