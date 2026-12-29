// The morning of Day 2, place by place in the order they are played
import { watch } from './places.js';
import { sendai } from './sendai.js';
import { ginzan } from './ginzan.js';
export function* buildDay21(w) { watch(w); yield* sendai(w); yield 1; yield* ginzan(w); yield 1; }
