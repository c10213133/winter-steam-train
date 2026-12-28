// The morning: Washo Market in Kushiro, a bowl of rice and whatever fish one likes on top. The place is in market.js
const T = (h, m = 0) => h * 60 + m;
export const LEVEL = {
  stamps: 3, day: 'Breakfast at the market', intro: 'Ten past eight, Kushiro', end: 'Two very happy bears', next: 'The station is five minutes away. The steam train is waiting.', multi: true,
  steps: [
    { id: 'rice', zone: 'market', at: T(8, 10), task: 'Buy a bowl of rice', hint: 'The lady at the rice counter, behind the first stalls', target: 'rice' },
    { id: 'crab', zone: 'market', at: T(8, 20), task: 'Photograph the king of the market', hint: 'A big red crab with spikes. {photo}', photo: 'crab', done: 'Middle Bear: "It has more elbows than I can count."' },
    { id: 'king', zone: 'market', at: T(8, 24), task: 'Buy a king crab', hint: 'The big tank on the left, where the cat sits', target: 'king', prompt: 'Look into the tank' },
    { id: 'bowl', zone: 'market', at: T(8, 45), task: 'Choose the fish for your bowl', hint: 'Slice by slice, whatever you like', target: 'fish', prompt: 'Make your bowl' },
    { id: 'eat', zone: 'market', at: T(9, 0), task: 'Eat at the tables in the middle', hint: 'Two seats are free', target: 'table', prompt: 'Sit down and eat' },
    { id: 'leave', zone: 'market', at: T(9, 40), task: 'Walk to the station', hint: 'Out of the big door, the train leaves at 11:05', target: 'door', prompt: 'Off to the train' },
  ],
  caps: {}, chapters: [[0, 'Washo Market', '08:10', 'Rice first, then the fish'], [2, 'The king crab', '08:24', 'Choose, guess, cook'], [3, 'Your own bowl', '08:45', 'Pick the toppings'], [4, 'Breakfast', '09:00', 'Down to the last grain']],
};
export const TALK = {
  rice: ['Rice lady', ['Good morning! First time? Then listen, it is easy.', 'You buy the rice from me. Big bowl for the big one, small bowl for the small one.', 'Then you go round the stalls and point at the fish you like. They put it on, slice by slice.', 'Careful with the crab. He looks at everybody like that.']],
};
export const FOOD = {};
