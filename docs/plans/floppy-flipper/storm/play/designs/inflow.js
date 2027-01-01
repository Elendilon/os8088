// INFLOW: a table that flows. The layout and the rules. World pixels and lines, 320 x 640.
//   the wire   one net of wire round the storm: two ways on to it (the east ramp, the side ramp off the upper flipper), two ways off it. Where it parts a flipper key throws the points
//   the circuit  WEST (right flipper) feeds the upper flipper; its SIDE ramp feeds the left; its EAST ramp feeds the right: once round without a stop is a lap
//   the hook   a cane of steel, as the radar draws one: up one side, over, and down the other; its stem is a wall of the lane of knockdowns
//   the road   its lights are the links of the chain. Five, and it is open
(function (root) {
const SF = typeof module !== 'undefined' ? require('../sengine.js') : root.SF, ST = typeof module !== 'undefined' ? require('../stables.js') : root.STABLES, {A, HZ, arc} = SF, DT = 1 / HZ, {lane, plunge, common, drop, letters, timers, show} = ST.kit;
const KIT = typeof module !== 'undefined' ? require('../kit.js') : root.KIT, ROAD = KIT.road(0), LINE = KIT.lineup(244, 239, 'EYE', {open: true});
// three points for each of these, on a curve through them: thin wire shows every corner
const SUB = 3, bow = P => { const o = []; for (let i = 0; i < P.length - 1; i++) { const [a, b, c, d] = [P[i - 1] ?? P[i], P[i], P[i + 1], P[i + 2] ?? P[i + 1]]; for (let k = 0; k < SUB; k++) { const t = k / SUB; o.push([0, 1, 2].map(j => +(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t)).toFixed(2))) } } return [...o, P[P.length - 1]] };
const RING = bow([[272, 390, 0], [275, 376, 3], [284, 360, 8], [295, 344, 13], [300, 326, 17], [300, 295, 19], [300, 176, 18], [297, 150, 17], [287, 126, 17], [268, 105, 16], [242, 93, 16], [210, 88, 15], [175, 88, 15], [140, 94, 14], [106, 107, 14], [76, 126, 13], [52, 146, 13], [36, 170, 12], [28, 198, 12], [27, 230, 12], [27, 300, 11],
  [30, 322, 11], [42, 341, 11], [63, 354, 11], [98, 362, 10], [145, 366, 10], [190, 369, 10], [214, 376, 10], [230, 393, 9], [239, 420, 8], [243, 460, 5], [244, 496, 2]]);
const SPUR = bow([[27, 300, 11], [27, 400, 9], [34, 430, 8], [50, 458, 6], [58, 480, 4], [59, 500, 2]]);
const SIDE = bow([[99, 207, 0], [83, 190, 6], [66, 173, 12], [51, 163, 15], [38, 160, 16], [29, 168, 15], [27, 190, 14], [27, 230, 12]]);
const at = k => { let s = 0; for (let i = 1; i <= k * SUB; i++) s += Math.hypot(RING[i][0] - RING[i - 1][0], (RING[i][1] - RING[i - 1][1]) * A); return s }, WIND = at(3), OVER = at(13), JOIN = at(19), FORK = at(20);
const LEGS = ['west', 'side', 'east'], NEXT = {west: 'side', side: 'east', east: 'west'}, GAP = 8;
function inflow(B) { const t = new B('inflow', 640); t.title = 'INFLOW'; t.field = 'field';
  t.shell(15, 289, true).foot(15, 289).display(88, 17).display(88, 436);
  // ---- the lane of knockdowns, and the hook that hangs on it
  LINE.build(t);
  t.strip([[109, 200], ...arc(165, 198, 56, 180, 360, 16)]).strip([[160, 210], [155, 197], [159, 185], [165, 181], [171, 185], [175, 197], [170, 210], [160, 210]]).zone('bend', 155, 152, 171, 177).insert('hook', 'arrow', 128, 262, 7, 'violet', -94);
  t.strip([[164, 151], [222, 134]], {id: 'tin'}).strip([[222, 148], [222, 98]]).post(222, 94).strip([[222, 124], [244, 130], [266, 147]], {id: 'tin'});
  t.bumper(70, 130, 0).bumper(116, 126, 1).bumper(92, 88, 2);
  // ---- the west lane: the storm breathes in there, and a ball going up it goes round the top and down to the upper flipper
  t.strip([[43, 160], [43, 258], [59, 304]]).post(60, 308).strip([[15, 446], [28, 453]]).zone('west', 17, 272, 46, 280).insert('west', 'arrow', 42, 386, 7.5, 'red', -76);
  t.fields.push({id: 'inflow', x0: 15, x1: 50, y0: 250 * A, y1: 400 * A, ax: 0, ay: -3600, k: 0}, {id: 'inW', x0: 15, x1: 72, y0: 300 * A, y1: 440 * A, ax: -1500, ay: 0, k: 0}, {id: 'inE', x0: 240, x1: 289, y0: 376 * A, y1: 440 * A, ax: 1500, ay: 0, k: 0}); t.spin('spin', 277, 196);
  t.art.guides.push([[289, 318], [283, 325]]); t.guide([[289, 316]], [279, 332]).fin([279, 332], 146, 40, 2, 'mid');
  for (let k = 0; k < 3; k++) t.standup('silo', k, 47, 184 + 24 * k, [1, 0]);
  t.zone('jet', 148, 8, 158, 74).insert('jetW', 'arrow', 116, 78, 6, 'blue', 0).insert('jetE', 'arrow', 188, 78, 6, 'blue', 180).zone('gate', 290, 118, 307, 130);
  // ---- the wire
  t.rail('ring', RING, {wire: 5 * SUB, w: 12}).rail('spur', SPUR, {on: false}).rail('side', SIDE, {wire: 3 * SUB, w: 12});
  t.insert('side', 'arrow', 122, 230, 7.5, 'blue', -137).insert('east', 'arrow', 243, 448, 7.5, 'amber', -60).insert('ptL', 'arrow', 52, 430, 6, 'green', 78).insert('ptR', 'arrow', 84, 374, 6, 'green', 4);
  // ---- the field
  ROAD.build(t);
  const road = t.zones.find(z => z.id === 'mouth'), X0 = road.x0;
  for (let k = 0; k < 3; k++) { const x = [88, 176, 214][k], y = [326, 318, 342][k]; t.zone('wheat' + k, x - 9, y - 8, x + 9, y + 8).insert('wheat' + k, 'star', x, y, 7.5, 'amber') }
  t.bank('hail', [19, 460], [19, 508], 'HAIL', [1, 0]); for (let k = 0; k < 3; k++) t.standup('barn', k, 287, 450 + 18 * k, [-1, 0]);
  LEGS.forEach((id, k) => t.insert('leg' + k, 'round', 128 + 24 * k, 506, 6.8, ['red', 'blue', 'amber'][k]).text(id.toUpperCase(), 128 + 24 * k, 517));
  const next = (g, id) => g.ready && g.ready === id ? (Math.floor(g.t * 7) % 2 ? 1 : .2) : .12;
  t.places = [['west', 'THE INFLOW', 29], ['east', 'THE EAST RAMP', 264], ['side', 'THE SIDE RAMP', 90], ['hook', 'THE HOOK', 158]].map(([id, name, x]) => ({id, name, x, lamp: id, idle: g => next(g, id)}));
  t.start = g => { g.free_ = 0; g.linkt = -99; g.links = 0; g.legs = 0; g.leg = ''; g.laps = 0; g.miles = 0; g.heat = 0; g.chase = 0; g.eyes = 1; g.pt = 1; g.best = 0; ROAD.start(g); lane(g) };
  const mile = g => { if (g.miles < 5) { g.miles++; g.emit2('mile', g.miles); if (g.miles === 5) { g.say('THE ROAD IS OPEN'); g.count('open') } } };
  // a shot made: the link of a chain, perhaps a leg of the circuit
  const link = (g, id) => { const ok = g.free_ - g.linkt < GAP; g.linkt = g.free_; g.links = ok ? g.links + 1 : 1; g.best = Math.max(g.best, g.links); g.made(id); g.count(id); g.pts(2500 * g.links); g.say(g.links > 1 ? 'LINK ' + g.links : {west: 'INFLOW', side: 'SIDE RAMP', east: 'EAST RAMP', hook: 'HOOK ECHO', catch: 'THE EYE HAS IT'}[id]); if (g.links > 1) { g.count('link'); mile(g) }
    if (LEGS.includes(id)) { g.legs = ok && NEXT[g.leg] === id ? g.legs + 1 : 1; g.leg = id; if (g.legs > 1) g.count('leg'); g.ready = NEXT[id]; if (g.legs % 3 === 0) { g.laps++; g.count('lap'); g.pts(30000 * g.laps); g.say('ONCE ROUND THE STORM'); g.emit2('grow', g.laps); g.laps % 2 ? g.rainOn() : g.stormOn() } } else if (!ok) { g.legs = 0; g.ready = null } };
  // onto the ring at s, as if it had come from its foot
  const wire = (g, s, v, pt) => { g.enter(g.T.rails[0], v); Object.assign(g.on, {s, top: true, over: true}); g.pt = pt; g.b.hide = false; g.b.r = 8 };
  t.tick = (g, edge, keys) => { const b = g.b; timers(g); if (b.st === 'serve') plunge(g, keys & 7); g.T.zones.find(z => z.id === 'mouth').x0 = g.miles === 5 ? X0 : 999; g.T.fields[0].k = b.st === 'free' && b.vy < -120 && b.vy > -790 ? 1 : 0; g.T.fields[1].k = g.T.fields[2].k = b.st === 'free' && b.vy < -200 ? 1 : 0;
    if (b.st === 'free' && b.x > 267 && b.x < 289 && b.y > 190 * A && b.y < 312 * A && b.vy > 150) b.vy -= (b.vy - 150) * .15;   // warm air comes up the right lane: what falls down it lands softly on the upper flipper
    if (b.st === 'free') { g.free_ += DT; if (g.links && g.free_ - g.linkt > GAP) { g.links = g.legs = 0; g.ready = null } if (g.chase > 0) { g.chase -= DT; if (g.chase <= 0) { g.chase = 0; g.say('IT GOT AWAY') } } }
    if (b.st === 'rail') { const o = g.on; if (edge & 1) g.pt = 0; if (edge & 2) g.pt = 1; if (edge & 3 && o.s < FORK) g.emit2('points', g.pt);
      if (o.r.id === 'ring') { if (!o.over && o.s > OVER) { o.over = true; g.pt = 1; link(g, 'east') } if (o.s >= FORK && !o.past) { o.past = true; if (!g.pt) g.on = {r: g.T.rails[1], s: o.s - FORK, v: o.v, top: true, hm: 99} } if (o.s > OVER) o.v = Math.min(o.v, 330); else if (o.s > WIND && o.v > 0) o.v = Math.max(o.v, 290) }
      if (g.on.r.id === 'spur' || g.on.s > FORK) g.on.v = Math.min(g.on.v, b.y / A > 455 ? 110 : 300) }
    if (b.st === 'road') { ROAD.tick(g, edge, g => { g.miles = 0; g.chase = 30; g.count('intercept'); g.pts(50000); g.say('INTERCEPT: ALL X3'); g.emit2('grow', 5); g.stormOn(); b.hide = true; g.hold(.8, q => { q.emit2('out', 5); wire(q, at(11), 240, 1) }) }); if (b.st === 'free') g.miles = 3 }
    g.mult = (g.chase > 0 ? 3 : 1) * g.eyes;
    const L = {}; for (let k = 0; k < 3; k++) L['leg' + k] = g.legs && (g.legs % 3 === 0 || [0, 1, 2].slice(0, g.legs % 3).some(d => LEGS[(LEGS.indexOf(g.leg) - d + 3) % 3] === LEGS[k])) ? 1 : 0;
    const on = b.st === 'rail'; L.jetW = L.jetE = g.t - (g.jett ?? -9) < 1.5 ? 1 : .08; L.ptL = on && !g.pt ? 1 : .08; L.ptR = on && g.pt ? 1 : .08; L.linego = .15; if (b.st !== 'road') for (let k = 0; k < 5; k++) L['mile' + k] = g.miles === 5 ? (Math.floor(g.t * 9) % 5 === k ? 1 : .35) : k < g.miles ? 1 : 0; show(g, L) };
  t.rule = (g, id, n) => { const b = g.b; if (id === 'bumper' && ++g.heat % 12 === 0) { g.say('CAPE: ONE MILE ON'); mile(g) } if (id === 'lost') { g.eyes = 1; g.links = g.legs = 0; g.ready = null; g.chase = 0 } if (common(g, id, n, lane)) return;
    if (LINE.rule(g, id, g => { link(g, 'catch'); g.pts(20000); g.eyes = Math.min(3, g.eyes + 1); g.say('THE EYE: ALL X' + g.eyes); mile(g); return false })) return;
    if (id === 'west') { if (b.vy < -200) link(g, 'west') }
    else if (id === 'bend') { if (Math.abs(b.vx) > 40) link(g, 'hook') }
    else if (id === 'side') { link(g, 'side'); g.pt = 0 }
    else if (id === 'side:end') wire(g, JOIN, Math.min(300, Math.hypot(b.vx, b.vy)), g.pt)
    else if (id === 'spin') { const v = Math.min(20, Math.abs(b.vy) / 40 | 0); g.pts(100 * v); g.emit2('spin', v) }
    else if (id === 'mouth') { if (g.miles === 5 && ROAD.enter(g)) g.say('DOWN THE ROAD') }
    else if (id === 'jet') { if (Math.abs(b.vx) > 90) { g.jett = g.t; g.count('jet'); g.pts(2000); g.emit2('lamp', 1) } }
    else if (id === 'gate') { if (b.vy < -60) { g.links = g.legs = 1; g.linkt = g.free_; g.leg = 'west'; g.ready = 'side' } }          // the plunger is the first link: let out softly, the ball comes down to the upper flipper
    else if (id === 'tin') { g.pts(200); g.emit2('knock') }
    else if (id === 'silo') letters(g, 'silo', n, 3, g => { g.pts(12000); g.say('THE SILO IS FULL'); mile(g) });
    else if (id === 'hail') drop(g, 'hail', n, 'HAIL', 2000, g => { g.say('HAIL'); g.pts(15000); g.stormOn() });
    else if (id === 'barn') letters(g, 'barn', n, 3, g => { g.pts(8000); g.say('BARN IS SHUT: BALL SAVE'); g.saved = Math.max(g.saved, g.t + 12) });
    else if (id.startsWith('wheat')) letters(g, 'wheat', +id[5], 3, g => { g.pts(8000); g.say('THE WHEAT LIES DOWN'); g.rainOn(18) }) };
  return t }
ST.inflow = inflow; if (typeof module !== 'undefined') module.exports = {inflow};
})(typeof window !== 'undefined' ? window : globalThis);
