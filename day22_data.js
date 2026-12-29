// Day 2, noon and afternoon: lunch in Yamagata, the cable car of Zao, the snow monsters. Places: inn.js, ropeway.js, juhyo.js
const T = (h, m = 0) => h * 60 + m;
export const LEVEL = {
  stamps: 4, day: 'The snow monsters', intro: 'Ten past twelve, Yamagata', end: 'The monsters say goodbye', next: 'Two hours on the bus, then dinner in Sendai.', multi: true,
  steps: [
    { id: 'lunch', zone: 'inn', at: T(12, 10), task: 'Sit down for lunch', hint: 'The table beside the open hearth is yours', target: 'table', prompt: 'Sit down' },
    { id: 'ticket', zone: 'ropeway', at: T(13, 50), task: 'Fetch your tickets', hint: 'The counter in the station at the foot of the mountain', target: 'counter' },
    { id: 'cabin', zone: 'ropeway', at: T(14, 0), task: 'Get into the cable car', hint: 'Up the stairs, the doors are open', target: 'gate', prompt: 'Get in' },
    { id: 'above', zone: 'cabin', at: T(14, 12), task: 'Photograph the trees from above', hint: 'Go to the big window. {photo}', photo: 'forest', done: 'Middle Bear: "They were trees at the bottom. What happened?"' },
    { id: 'jizo', zone: 'juhyo', at: T(14, 25), task: 'Find the stone Jizo', hint: 'A red cap in the snow. In summer he is taller than Big Bear', target: 'jizo', prompt: 'Say hello' },
    { id: 'monster', zone: 'juhyo', at: T(14, 40), task: 'Photograph a snow monster', hint: 'The big ones stand down the slope. {photo}', photo: 'monster', done: 'Big Bear: "Do not wake them. They look like Mondays."' },
    { id: 'hide', zone: 'juhyo', at: T(14, 55), task: 'Play hide and seek', hint: 'Middle Bear knows a very good place', target: 'hide', prompt: 'Close your eyes and count' },
    { id: 'down', zone: 'juhyo', at: T(15, 50), task: 'Back to the cable car', hint: 'The station with the two round lamps, before the sun goes', target: 'station', prompt: 'Go inside' },
  ],
  caps: { inn: ['Lunch in Yamagata', '12:10, taro stew and buckwheat noodles'], ropeway: ['Zao, the foot of the mountain', '13:50, 855 metres high'], cabin: ['In the cable car', '1,331 metres and rising'], juhyo: ['The top', '14:25, 1,661 metres high'] },
  chapters: [[0, 'Lunch in Yamagata', '12:10', 'A pot over the fire'], [1, 'The cable car', '13:50', 'Two cabins, one mountain'], [4, 'The top', '14:25', 'Who left the monsters out here?'], [6, 'Hide and seek', '14:55', 'One of them is not a monster']],
};
export const TALK = {
  counter: ['Station man', ['Two for the top? Mind the wind, it is minus eleven up there.', 'First the big cabin, then you change to the second line in the middle.', 'The monsters are only trees in ice. That is what we tell everybody.']],
};
export const FOOD = {};
