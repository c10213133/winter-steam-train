// The trip as a whole. key: a name of its own for every game (saved trips and the offline copy use it; several games may live on one site)
export const TRIP = { key: 'winter-steam', title: 'Big Bear & Middle Bear in the Snow Country' };
// The page "Choose a day": one entry per day. A day without a level (addDay in levels.js) shows as "Coming soon".
export const DAYS = [
  // day: the day of the trip (never a date). A day may have several parts, each loaded by itself. d: the hour it begins
  { id: 'day21', day: 'Day 2', d: '07:10', title: 'Sendai to Ginzan Onsen', place: 'The lamp town in the snow', plan: ['07:10 The bus at Sendai station', '10:05 Wooden inns and a red bridge', '10:20 Curry bread', '10:40 The foot bath'] },
  { id: 'day22', day: 'Day 2', d: '12:10', title: 'The snow monsters of Zao', place: 'Yamagata, up by cable car', plan: ['12:10 Lunch at the hearth', '13:50 The cable car', '14:25 The snow monsters', '14:55 Hide and seek'] },
  { id: 'day23', day: 'Day 2', d: '18:30', title: 'Beef tongue in Sendai', place: 'Down the stairs, to the charcoal', plan: ['18:30 The covered street', '18:55 Two seats at the counter', '19:05 At the grill'] },
  { id: 'day0', day: 'Day 11', d: '08:10', title: 'Breakfast at the market', place: 'Washo Market, Kushiro', plan: ['08:10 A bowl of rice', '08:24 Buy a king crab', '08:45 Choose your fish', '09:00 Breakfast'] },
  { id: 'day1', day: 'Day 11', d: '11:05', title: 'Kushiro to Shibecha', place: 'The winter steam train, Hokkaido', plan: ['10:50 Kushiro station', '11:05 On board', '12:12 The cranes of Kayanuma', '12:35 Shibecha'] },
  { id: 'day2', day: 'Day 11', d: '13:30', title: 'Shibecha to the sea', place: 'By bus to Shiretoko', plan: ['13:30 The bus leaves', '14:20 Lake Mashu', '15:20 Mount Io', '17:05 Oshinkoshin Falls'] },
];
// filled by addDay() in levels.js
export const LEVELS = {}, TALK = {}, FOOD = {};
