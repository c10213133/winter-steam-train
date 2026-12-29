// Day 2, the evening: back in Sendai, through the arcade to the beef tongue counter. Places: arcade.js, tongue.js
const T = (h, m = 0) => h * 60 + m;
export const LEVEL = {
  stamps: 2, day: 'Dinner in Sendai', intro: 'Half past six, Sendai', end: 'Day 2 is done', next: 'Snow on the hats, barley in the fur. Sleep well.', multi: true,
  steps: [
    { id: 'walk', zone: 'arcade', at: T(18, 30), task: 'Walk through the arcade', hint: 'The restaurant is down a stair, half way along', target: 'stairs' , prompt: 'Look at the sign' },
    { id: 'number', zone: 'arcade', at: T(18, 40), task: 'Take a number', hint: 'The little machine at the top of the stairs', target: 'machine', prompt: 'Take a number' },
    { id: 'counter', zone: 'tongue', at: T(18, 55), task: 'Sit down at the counter', hint: 'Right in front of the charcoal', target: 'seat', prompt: 'Sit down' },
    { id: 'grill', zone: 'tongue', at: T(19, 5), task: 'Help the cook at the grill', hint: 'He nods at you. That means yes', target: 'seat', prompt: 'Watch the fire' },
    { id: 'feast', zone: 'tongue', at: T(19, 15), task: 'Eat it while it is hot', hint: 'Tongue, barley rice, oxtail soup', target: 'seat', prompt: 'Eat' },
  ],
  caps: { arcade: ['Sendai, the covered street', '18:30, everybody is hungry'], tongue: ['Down the stairs', '18:55, smoke, salt and a warm counter'] },
  chapters: [[0, 'The arcade', '18:30', 'Lamps, shops and a smell of charcoal'], [2, 'The counter', '18:55', 'Two stools at the fire'], [3, 'The grill', '19:05', 'Salt, fire, turn']],
};
export const TALK = {};
export const FOOD = {};
