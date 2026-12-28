// The afternoon: the bus that waits for the steam train, Lake Mashu, Mount Io, the falls of Oshinkoshin. Places: coach.js, mashu.js, io.js, falls.js
const T = (h, m = 0) => h * 60 + m;
export const LEVEL = {
  stamps: 5, day: 'The bus to the sea', intro: '13:20, Shibecha station', end: 'You made it to Utoro', next: 'A steam train, a blue lake, a smoking mountain and a sea of ice. All in one day.', multi: true,
  steps: [
    { id: 'driver', zone: 'stop', at: T(13, 20), task: 'Find the bus driver', hint: 'The bus waits in front of the station', target: 'driver' },
    { id: 'bags', zone: 'stop', task: 'Put the suitcase in the bus', hint: 'The big flap on the side is open', target: 'boot', prompt: 'Load the suitcase' },
    { id: 'getin', zone: 'stop', task: 'Get on the bus', hint: 'The front door', target: 'busdoor', prompt: 'Get on' },
    { id: 'ride1', zone: 'bus', at: T(13, 30), task: 'Take the seats by the window', hint: 'Free seating. The row with the big window', target: 'seat', prompt: 'Sit by the window' },
    { id: 'lake', zone: 'mashu', at: T(14, 20), task: 'Photograph Lake Mashu', hint: 'Up the steps to the glass rail. {photo}', photo: 'lake', done: 'Big Bear: "So that is where they keep the blue."' },
    { id: 'soft', zone: 'mashu', at: T(14, 32), task: 'Try the blue ice cream', hint: 'The counter in the rest house', target: 'soft', prompt: 'Two Mashu Blue, please' },
    { id: 'back1', zone: 'mashu', at: T(14, 48), task: 'Back to the bus', hint: 'It leaves at 14:50', target: 'bus', prompt: 'Get on' },
    { id: 'ride2', zone: 'bus', at: T(14, 50), task: 'Go back to your seats', hint: 'It is warm in here', target: 'seat', prompt: 'Sit down' },
    { id: 'steam', zone: 'io', at: T(15, 20), task: 'Photograph the yellow vents', hint: 'Follow the sound. {photo}', photo: 'vent', done: 'Middle Bear: "It smells of eggs. Who has eggs?"' },
    { id: 'warm', zone: 'io', at: T(15, 28), task: 'Warm your paws in the steam', hint: 'Where the steam comes over the rope', target: 'warm', prompt: 'Warm your paws' },
    { id: 'back2', zone: 'io', at: T(15, 38), task: 'Back to the bus', hint: 'It leaves at 15:40', target: 'bus', prompt: 'Get on' },
    { id: 'ride3', zone: 'bus', at: T(16, 40), task: 'Look for the drift ice', hint: 'The sea is on the left. {photo}', photo: 'ice', done: 'Big Bear: "The sea is wearing a white coat too."' },
    { id: 'climb', zone: 'falls', at: T(17, 5), task: 'Climb to the frozen falls', hint: 'Up the stairs beside the road', target: 'deck', prompt: 'Look up' },
    { id: 'falls', zone: 'falls', at: T(17, 9), task: 'Photograph the twin falls', hint: '{photo}. Two streams, one of them asleep', photo: 'falls', done: 'Middle Bear: "They fell and froze. Brave."' },
    { id: 'sea', zone: 'falls', at: T(17, 16), task: 'Watch the last light on the ice', hint: 'Down again, at the wall by the sea', target: 'sea', prompt: 'Stay a moment' },
  ],
  caps: { stop: ['Shibecha station', '13:20, ten minutes to the bus'], bus: ['On the bus', 'Next stop, please'], mashu: ['Lake Mashu', '14:20, thirty minutes'], io: ['Mount Io', '15:20, twenty minutes'], falls: ['Oshinkoshin Falls', '17:05, fifteen minutes'] },
  chapters: [[0, 'The bus at Shibecha', '13:20', 'It has waited for the train'], [3, 'On the bus', '13:30', 'Larches, snow and warm seats'], [4, 'Lake Mashu', '14:20', 'The bluest lake'], [8, 'Mount Io', '15:20', 'The mountain that breathes'], [11, 'The coast road', '16:40', 'Ice as far as one can see'], [12, 'Oshinkoshin Falls', '17:05', 'Twin falls at dusk']],
};
export const TALK = {
  driver: ['Bus driver', ['Two bears from the steam train? I have been waiting for you.', 'No paper ticket needed. Just show me the number on your phone. Thank you.', 'Your suitcase goes in the side and can stay there all afternoon.', 'First the lake, then the smoking mountain, then the falls by the sea. Sit wherever you like!']],
};
export const FOOD = {};
