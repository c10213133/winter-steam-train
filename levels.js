// Registry of days. Each day lives in its own files: dayN_data.js (steps, talk, food), dayN.js (scenes), and its models (build_*.py -> *.json).
import { TRIP, DAYS, LEVELS, TALK, FOOD } from './data.js';
export { TRIP, DAYS, LEVELS, TALK, FOOD };
// id -> { json: model file, size: its bytes (progress bar; pack.py fills it in), needs: other entries that must stand first, build: () => Promise<(world, models) => void> }
// days.js builds the entries a day needs when it starts and frees them when another day does, so build() may run many times.
export const REG = {};
const BASE = {}; // several days may use the same food names, so each day puts its own lines back when it starts
export const useFood = id => Object.assign(FOOD, BASE, LEVELS[id].food);
export function addDay(id, reg, { level, talk = {}, food = {} }) {
  REG[id] = reg; LEVELS[id] = level; level.food = food; Object.assign(TALK, talk); Object.assign(FOOD, food); const d = DAYS.find(q => q.id === id); if (d) d.open = true;
}
// models that several days share: REG.name = { json, size, build }, then needs: ['name'] in the day
REG.inside = { json: 'inside.json', size: 199382, build: () => import('./day1.js').then(m => m.kitMore) };
REG.snow = { json: 'snow.json', size: 187326, build: () => import('./day1.js').then(m => m.kitMore) };
REG.beasts = { json: 'beasts.json', size: 63819, build: () => import('./day1.js').then(m => m.kitMore) };
const N0 = ['snow'], N2 = ['snow']; // models the morning and the afternoon need
// market: models of market.js. build_market.py
REG.market = { json: 'market.json', size: 171282, build: () => import('./day1.js').then(m => m.kitMore) }; N0.push('market');
// .
// coach: models of coach.js. build_coach.py
REG.coach = { json: 'coach.json', size: 99636, build: () => import('./day1.js').then(m => m.kitMore) }; N2.push('coach');
// .
// mashu: models of mashu.js. build_mashu.py
REG.mashu = { json: 'mashu.json', size: 86881, build: () => import('./day1.js').then(m => m.kitMore) }; N2.push('mashu');
// .
// io: models of io.js. build_io.py
REG.io = { json: 'io.json', size: 94158, build: () => import('./day1.js').then(m => m.kitMore) }; N2.push('io');
// .
// falls: models of falls.js. build_falls.py
REG.falls = { json: 'falls.json', size: 57027, build: () => import('./day1.js').then(m => m.kitMore) }; N2.push('falls');
// .
const N21 = ['snow', 'coach'], N22 = ['snow'], N23 = ['snow']; // Day 2: morning, afternoon, evening
// sendai: models of sendai.js. build_sendai.py
REG.sendai = { json: 'sendai.json', size: 70518, build: () => import('./day1.js').then(m => m.kitMore) }; N21.push('sendai');
// .
// ginzan: models of ginzan.js. build_ginzan.py
REG.ginzan = { json: 'ginzan.json', size: 143308, build: () => import('./day1.js').then(m => m.kitMore) }; N21.push('ginzan');
// .
// inn: models of inn.js. build_inn.py
REG.inn = { json: 'inn.json', size: 95261, build: () => import('./day1.js').then(m => m.kitMore) }; N22.push('inn', 'coach');
// .
// ropeway: models of ropeway.js. build_ropeway.py
REG.ropeway = { json: 'ropeway.json', size: 167310, build: () => import('./day1.js').then(m => m.kitMore) }; N22.push('ropeway');
// .
// juhyo: models of juhyo.js. build_juhyo.py
REG.juhyo = { json: 'juhyo.json', size: 157425, build: () => import('./day1.js').then(m => m.kitMore) }; N22.push('juhyo');
// .
// arcade: models of arcade.js. build_arcade.py
REG.arcade = { json: 'arcade.json', size: 103576, build: () => import('./day1.js').then(m => m.kitMore) }; N23.push('arcade');
// .
// tongue: models of tongue.js. build_tongue.py
REG.tongue = { json: 'tongue.json', size: 128808, build: () => import('./day1.js').then(m => m.kitMore) }; N23.push('tongue');
// .
// one line for every day. The id is the name of its files: day2 -> day2_data.js, day2.js (zones.py and the tests rely on it)
import { LEVEL as L0, TALK as T0, FOOD as F0 } from './day0_data.js';
import { LEVEL as L2, TALK as T2, FOOD as F2 } from './day2_data.js';
import { LEVEL as L1, TALK as T1, FOOD as F1 } from './day1_data.js';
import { LEVEL as L21, TALK as T21, FOOD as F21 } from './day21_data.js';
import { LEVEL as L22, TALK as T22, FOOD as F22 } from './day22_data.js';
import { LEVEL as L23, TALK as T23, FOOD as F23 } from './day23_data.js';
addDay('day21', { needs: N21, build: () => import('./day21.js').then(m => m.buildDay21) }, { level: L21, talk: T21, food: F21 });
addDay('day22', { needs: N22, build: () => import('./day22.js').then(m => m.buildDay22) }, { level: L22, talk: T22, food: F22 });
addDay('day23', { needs: N23, build: () => import('./day23.js').then(m => m.buildDay23) }, { level: L23, talk: T23, food: F23 });
addDay('day0', { needs: N0, build: () => import('./day0.js').then(m => m.buildDay0) }, { level: L0, talk: T0, food: F0 });
addDay('day2', { needs: N2, build: () => import('./day2.js').then(m => m.buildDay2) }, { level: L2, talk: T2, food: F2 });
addDay('day1', { needs: ['inside', 'snow', 'beasts'], build: () => import('./day1.js').then(m => m.buildDay1) }, { level: L1, talk: T1, food: F1 });

// hints name the right button: phones have a Photo button, keyboards have F
const shot = matchMedia('(pointer:coarse)').matches ? 'Tap Photo' : 'Press F'; for (const id in LEVELS) for (const s of LEVELS[id].steps) s.hint = s.hint.replace('{photo}', shot);
