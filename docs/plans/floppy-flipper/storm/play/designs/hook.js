// HOOK ECHO: the layout and the rules. World pixels and lines, 320 x 640.
//   the ring    the track goes right round the storm, the way it turns: a ramp up at its right, over the top on the second storey, down the wires at its left, and under it to a flipper, whose long shot is the lift up again
//   the anvil   the second storey: clear plastic in the shape of a storm's top. Two flippers, three down in line and the catch over them, two bumpers, COLD air, SUN, and the way into the wires
//   the field   the road into the picture, WARM air, HAIL hung under the anvil, the lane that SPINs
// WARM, COLD and SPIN make a tornado; how often the ball goes round before it comes down to the main pair is its number, and EF5 is the one to tell people about
(function (root) {
const SF = typeof module !== 'undefined' ? require('../sengine.js') : root.SF, ST = typeof module !== 'undefined' ? require('../stables.js') : root.STABLES, {A, HZ, arc} = SF, DT = 1 / HZ, {lane, plunge, common, drop, letters, timers, show, ride, riding} = ST.kit;
const KIT = typeof module !== 'undefined' ? require('../kit.js') : root.KIT, ROAD = KIT.road(1.5), EYE = KIT.lineup(190, 138, 'EYE', {id: 'eye', step: 17});
const WIRE = [[27, 128, 26], [27, 165, 26], [32, 200, 26], [42, 230, 25], [47, 262, 24], [47, 300, 23], [51, 326, 22], [66, 346, 21], [94, 357, 20], [130, 361, 19], [165, 362, 18], [200, 361, 16], [226, 359, 13]];
function hook(B) { const t = new B('hook', 640); t.title = 'HOOK ECHO'; t.ridey = 296; t.field = 'fcounty';
  t.shell(15, 289, true).foot(15, 289).display(48, 11).display(24, 436);
  // ---- upstairs: the anvil. The shooter's lane climbs, so every ball begins here
  t.deck([...arc(85, 64, 70, 180, 270, 6), ...arc(237, 64, 70, 270, 360, 6), [307, 186], [289, 186], [226, 224], [136, 224], [15, 170]]); t.zone('laneup', 290, 140, 306, 156);
  t.on(1).line([[289, 128], [307, 116]], {r: 1, oneway: [0, -1]}).strip([[289, 128], [289, 160]]);
  t.art.guides.push([[15, 150], [103, 193]], [[289, 158], [227, 193]]); t.guide([[15, 150]], [117, 200]).guide([[289, 158]], [213, 200]).fin([117, 200], 26, 37, 1, 'topL').fin([213, 200], 154, 37, 2, 'topR');
  t.strip([[112, 212], [140, 223]]).strip([[218, 212], [190, 223]]); EYE.build(t); t.bumper(62, 119, 0).bumper(100, 150, 1).bumper(240, 108, 3).bank('sun', [43, 103], [78, 80], 'SUN', [.6, .8]);
  for (let k = 0; k < 3; k++) t.standup('cold', k, 165, 90 + 21 * k, [-1, 0]);
  t.zone('jet', 148, 8, 156, 66).insert('hook', 'arrow', 27, 106, 7, 'violet', 90).on(0);
  // ---- what hangs under it: the floor's ceiling, HAIL, and a bumper
  t.strip([[15, 190], [134, 219]]).strip([[134, 219], [226, 219]], {id: 'base'}).strip([[226, 219], [289, 190]]).bank('hail', [62, 207], [130, 223.5], 'HAIL', [-.28, .96]).bumper(229, 239, 2);
  // ---- left: the lane that spins, and the lift over it, which is open to the field as well
  t.strip([[48, 284], [48, 388]]).post(48, 280).post(48, 392).spin('mill', 31, 318).zone('lift', 16, 206, 44, 236).insert('lift', 'arrow', 31, 414, 8, 'green', -90); t.art.holes.push([30, 218]);
  // ---- right: the ramp, and the flipper at the end of the wires
  t.strip([[249, 207], [249, 372]]).post(249, 376).insert('ramp', 'arrow', 268, 404, 8, 'red', -90);
  t.rail('inflow', [[268, 376, 0], [268, 360, 0], [270, 300, 13], [270, 236, 26], [270, 160, 26]], {wire: 3, to: 1, w: 15}).rail('hook', WIRE, {from: 1, min: 0, w: 14});
  t.fin([242, 384], 147, 36, 2, 'side');
  t.strip([[289, 454], [264, 466]]);
  ROAD.build(t); for (let k = 0; k < 3; k++) t.standup('warm', k, 52, 304 + 24 * k, [1, 0]);
  // ---- the funnel: a lamp a turn, and what makes it
  t.insert('jobwarm', 'round', 104, 500, 6.5, 'red').text('WARM', 104, 511).insert('jobcold', 'round', 200, 500, 6.5, 'blue').text('COLD', 200, 511).insert('jobspin', 'round', 152, 494, 6.5, 'green').text('SPIN', 168, 494);
  for (let k = 0; k < 5; k++) { const w = [20, 15, 11, 7, 4.5][k], x = 152 + [0, 1, 1, -1, -4][k], y = 506 + 7 * k; t.lamps['ef' + k] = 0; t.art.inserts.push(['ef' + k, Array.from({length: 20}, (_, i) => [x + w * Math.cos(i * Math.PI / 10), y + 2.6 * Math.sin(i * Math.PI / 10)]), SF.COL.amber]) }
  t.places = [{id: 'inflow', name: 'THE RAMP', x: 268, lamp: 'ramp', idle: () => .2}, {id: 'lift', name: 'THE LIFT', x: 31, lamp: 'lift', idle: () => .2}, {id: 'eye', name: 'THE CATCH', x: 190, lamp: 'eyego', idle: () => .2}, {id: 'road', name: 'THE ROAD', x: 180, lamp: 'mile0', idle: () => .15}, {id: 'hook', name: 'THE HOOK', x: 50, lamp: 'hook', idle: g => g.twist > 0 ? 1 : .25}];
  t.start = g => { ROAD.start(g); g.air = {warm: 0, cold: 0, spin: 0}; g.turns = 0; g.twist = 0; g.best = 0; g.mill = 0; g.eyes = 0; lane(g) };
  const air = (g, k, name) => { g.pts(g.air[k] ? 3000 : 10000); g.say(name); if (g.air[k] || g.twist > 0) return; g.air[k] = 1; g.emit2('lamp', 0); if (g.air.warm && g.air.cold && g.air.spin) { g.air = {warm: 0, cold: 0, spin: 0}; g.twist = 45; g.count('tornado'); g.say('TORNADO ON THE GROUND'); g.emit2('grow', 5); g.stormOn() } };
  const turning = (g, v) => { g.mill += v; if (g.mill >= 30) { g.mill = 0; air(g, 'spin', 'IT IS TURNING') } };
  const round = g => { g.turns = Math.min(5, g.turns + 1); g.best = Math.max(g.best, g.turns); g.count('hook'); g.count('ef' + g.turns); g.pts(5000 * g.turns * (g.twist > 0 ? 3 : 1)); g.say(g.twist > 0 ? 'EF' + g.turns : 'ROUND THE STORM ' + g.turns); g.emit2('turn', g.turns); if (g.turns === 5) { g.pts(g.twist > 0 ? 500000 : 100000); g.say(g.twist > 0 ? 'EF5' : 'FIVE TIMES ROUND'); g.emit2('grow', 5); g.turns = 0 } };
  t.tick = (g, edge, keys) => { const b = g.b; timers(g); if (b.st === 'serve') plunge(g, keys & 7);
    if (b.st === 'free' && g.twist > 0) { g.twist -= DT; if (g.twist <= 0) { g.twist = 0; g.turns = 0; g.say('IT LIFTS') } }
    if (b.st === 'road') ROAD.tick(g, edge, g => { if (g.stats.far % 2) g.rainOn(); ride(g, 3) });
    if (b.st === 'serve') g.came = false;
    if (b.st === 'ride') { g.came = true; riding(g, edge, (g, top) => { g.free(140, 120, -60 + 120 * g.rnd(), -200, 1); g.pts(5000 * top); g.say('UPSTAIRS'); g.emit2('out', top) });
      if (b.st === 'free' && !b.z && b.y / A < 240) { const d = b.vx < 0 ? 0 : 1; g.free(d ? 262 : 134, 130, d ? -60 : -120, -240, 1) } }          // let go late: it is over the anvil already
    const L = {}; for (const k of ['warm', 'cold', 'spin']) L['job' + k] = g.twist > 0 ? (Math.floor(g.t * 8) % 2 ? 1 : .2) : g.air[k]; for (let k = 0; k < 5; k++) L['ef' + k] = k < g.turns ? 1 : g.twist > 0 && k === g.turns ? (Math.floor(g.t * 6) % 2 ? .8 : .1) : 0;
    const m0 = g.lit.mile0; show(g, L); if (b.st === 'road') g.lit.mile0 = m0 > .5 ? 1 : 0 };
  t.rule = (g, id, n) => { const b = g.b; if (id === 'lost') { g.turns = g.twist = 0; g.mult = 1 } if (common(g, id, n, lane)) return;
    if (EYE.rule(g, id, g => { g.made('eye'); g.eyes++; g.count('eye'); g.pts(20000); g.mult = Math.min(4, g.mult + 1); g.say('ALL X' + g.mult); return false })) return;
    if (id === 'laneup') { if (b.vy < 0) { b.z = 1; b.h = SF.DECK } }
    else if (id === 'flip') { if ((n === 'left' || n === 'right') && !(g.twist > 0)) g.turns = 0 }
    else if (id === 'mouth') ROAD.enter(g);
    else if (id === 'inflow') { g.made('inflow'); g.count('ramp'); g.pts(3000); g.say('UP THE RAMP'); g.came = true }
    else if (id === 'lift') { g.made('lift'); g.count('lift'); g.pts(3000); g.say('GOING UP'); g.came = true; b.hide = true; g.emit2('road'); g.carry([[30, 218], [22, 120], [40, 50]], .7, q => { q.b.hide = false; q.emit2('kick'); q.free(44, 46, 330 + 60 * q.rnd(), -110, 1) }) }
    else if (id === 'hook:end') { b.vx = 0; b.vy = 40; g.made('hook'); if (g.came) round(g); else { g.pts(3000); g.say('STRAIGHT ROUND') } g.came = false }
    else if (id === 'mill') { const v = Math.min(20, Math.abs(b.vy) / 40 | 0); g.pts(100 * v); g.emit2('spin', v); turning(g, v) }
    else if (id === 'base') { g.pts(300); g.emit2('knock'); g.count('knock'); turning(g, 4) }
    else if (id === 'jet') { if (Math.abs(b.vx) > 90) { g.count('jet'); g.pts(2000); g.emit2('mile', 1); turning(g, 3) } }
    else if (id === 'sun') drop(g, 'sun', n, 'SUN', 3000, g => { g.say('OUT IN THE SUN'); g.pts(20000); g.stormOn() });
    else if (id === 'hail') drop(g, 'hail', n, 'HAIL', 2000, g => { g.say('HAIL'); g.pts(15000); g.rainOn() });
    else if (id === 'cold') letters(g, id, n, 3, g => { air(g, 'cold', 'COLD AIR'); g.saved = Math.max(g.saved, g.t + 10) }); else if (id === 'warm') letters(g, id, n, 3, g => { air(g, 'warm', 'WARM AIR'); g.rainOn(20) }) };
  return t }
ST.hook = hook; if (typeof module !== 'undefined') module.exports = {hook};
})(typeof window !== 'undefined' ? window : globalThis);
