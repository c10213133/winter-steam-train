// Day 2, the morning: the tour bus from Sendai to Ginzan Onsen. Places: sendai.js, ginzan.js
const T = (h, m = 0) => h * 60 + m;
export const LEVEL = {
  stamps: 3, day: 'The lamp town in the snow', intro: 'Ten past seven, Sendai station', end: 'Full of curry bread', next: 'Lunch is waiting. After that come the monsters.', multi: true,
  steps: [
    { id: 'guide', zone: 'sendai', at: T(7, 10), task: 'Find the tour leader', hint: 'She holds up a yellow flag at the bus stop, east side', target: 'guide' },
    { id: 'coach', zone: 'sendai', at: T(7, 20), task: 'Get on the tour bus', hint: 'The front door is open. Ten minutes early is on time', target: 'busdoor', prompt: 'Get on' },
    { id: 'inns', zone: 'ginzan', at: T(10, 5), task: 'Photograph the wooden inns', hint: 'From the first bridge. {photo}', photo: 'inns', done: 'Middle Bear: "Nobody told them which century it is."' },
    { id: 'bread', zone: 'ginzan', at: T(10, 20), task: 'Buy the famous curry bread', hint: 'Follow the smell, the small shop on the right', target: 'bread', prompt: 'Two curry breads, please' },
    { id: 'foot', zone: 'ginzan', at: T(10, 40), task: 'Warm your feet', hint: 'The foot bath beside the river', target: 'foot', prompt: 'Paws in' },
    { id: 'shiro', zone: 'ginzan', at: T(11, 0), task: 'Find the waterfall', hint: 'At the far end of the street. {photo}', photo: 'shiro', done: 'Big Bear: "Twenty-two metres of cold. No, thank you."' },
    { id: 'shuttle', zone: 'ginzan', at: T(11, 25), task: 'Back to the shuttle bus', hint: 'Down the street, where you came in', target: 'bus', prompt: 'Get on' },
  ],
  caps: { ginzan: ['Ginzan Onsen', '10:05, an hour and a half'] },
  chapters: [[0, 'Sendai station, east side', '07:10', 'A yellow flag and an early bus'], [2, 'Ginzan Onsen', '10:05', 'Wooden inns, snow and steam'], [4, 'The foot bath', '10:40', 'Four paws in hot water'], [5, 'The waterfall', '11:00', 'The end of the street']],
};
export const TALK = {
  guide: ['Tour leader', ['Good morning! Two bears? You are on my list. You are my whole list.', 'First Ginzan Onsen, then lunch, then the cable car up to the snow monsters.', 'We are back here at six. Please do not feed the driver.']],
};
export const FOOD = {};
