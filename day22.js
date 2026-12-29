// Noon and afternoon of Day 2, place by place in the order they are played
import { watch } from './places.js';
import { inn } from './inn.js';
import { ropeway, cabin } from './ropeway.js';
import { juhyo } from './juhyo.js';
export function* buildDay22(w) { watch(w); yield* inn(w); yield 1; yield* ropeway(w); yield 1; yield* cabin(w); yield 1; yield* juhyo(w); yield 1; }
