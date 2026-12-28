// The morning at the market
import { watch } from './places.js';
import { market } from './market.js';
export function* buildDay0(w) { watch(w); yield* market(w); yield 1; }
