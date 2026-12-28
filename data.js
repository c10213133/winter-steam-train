// The trip as a whole. key: a name of its own for every game (saved trips and the offline copy use it; several games may live on one site)
export const TRIP = { key: 'winter-steam', title: 'Big Bear & Middle Bear on the Winter Steam Train' };
// The page "Choose a day": one entry per day. A day without a level (addDay in levels.js) shows as "Coming soon".
export const DAYS = [
  { id: 'day0', d: '08:10', title: 'Breakfast at the market', place: 'Washo Market, Kushiro', plan: ['08:10 A bowl of rice', '08:24 Buy a king crab', '08:45 Choose your fish', '09:00 Breakfast'] },
  { id: 'day1', d: '11:05', title: 'Kushiro to Shibecha', place: 'The winter steam train, Hokkaido', plan: ['10:50 Kushiro station', '11:05 On board', '12:12 The cranes of Kayanuma', '12:35 Shibecha'] },
  { id: 'day2', d: '13:30', title: 'Shibecha to the sea', place: 'By bus to Shiretoko', plan: ['13:30 The bus leaves', '14:20 Lake Mashu', '15:20 Mount Io', '17:05 Oshinkoshin Falls'] },
];
// filled by addDay() in levels.js
export const LEVELS = {}, TALK = {}, FOOD = {};
