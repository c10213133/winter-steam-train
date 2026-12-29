// The evening of Day 2, place by place in the order they are played
import { watch } from './places.js';
import { arcade } from './arcade.js';
import { tongue } from './tongue.js';
export function* buildDay23(w) { watch(w); yield* arcade(w); yield 1; yield* tongue(w); yield 1; }
