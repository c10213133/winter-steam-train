// The afternoon by bus, place by place in the order they are played
import { watch } from './places.js';
import { stop, ride } from './coach.js';
import { mashu } from './mashu.js';
import { io } from './io.js';
import { falls } from './falls.js';
export function* buildDay2(w) { watch(w); yield* stop(w); yield 1; yield* ride(w); yield 1; yield* mashu(w); yield 1; yield* io(w); yield 1; yield* falls(w); yield 1; }
