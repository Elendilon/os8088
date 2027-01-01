// HAILSTONE: the layout and the rules. World pixels and lines, 320 x 640. In the shape of ../county.js.
//   the ball has a temperature   what is AMBER warms it, what is BLUE chills it, and its own colour says which it is
//   warm                         the updraft under the storm carries it: up, off the floor, on to the anvil (the deck), and there it weighs less
//   cold                         an ordinary ball, and a hard one: it breaks the windows, and goes through the knockdowns, further the bigger the stone
//   the stone                    warm up, frozen up there, cold down: a coat of ice each time. The freezer behind the knockdowns is where a stone is kept
(function (root) {
const node = typeof module !== 'undefined', SF = node ? require('../sengine.js') : root.SF, ST = node ? require('../stables.js') : root.STABLES, KIT = node ? require('../kit.js') : root.KIT;
const {A, HZ} = SF, DT = 1 / HZ, {lane, plunge, common, drop, letters, timers, show} = ST.kit, ROAD = KIT.road(1.5), ICE = KIT.lineup(37, 330, 'ICE', {id: 'ice', open: true});
// the house at HOUSE=-5.4,46 of ../photo/field.py, by ../house.py
const HOME = {outline: [[84.2, 390.4], [85.6, 365.1], [95.6, 349.4], [142.7, 348.1], [148.9, 365.7], [145.8, 389.0], [133.9, 391.1], [127.9, 391.4]], windows: [[[93.9, 385.7], [98.8, 385.8], [98.8, 378.0], [93.9, 377.9]], [[94.2, 373.3], [99.1, 373.4], [99.1, 365.5], [94.2, 365.5]], [[108.3, 373.4], [113.4, 373.4], [113.4, 365.4], [108.3, 365.4]], [[122.9, 373.4], [128.2, 373.4], [128.2, 365.3], [122.9, 365.3]], [[123.2, 386.2], [128.5, 386.3], [128.5, 378.2], [123.2, 378.1]]], door: [105.5, 391.5]};
const SIZE = ['NO ICE', 'PEA', 'PENNY', 'GOLF BALL', 'TENNIS BALL', 'SOFTBALL'], MAX = 3, HOR = 372;
const DECK = [[95, 76], [289, 76], [289, 170], [206, 212], [196, 224], [108, 224], [95, 206]];
function hail(B) { const t = new B('hail', 640); t.title = 'HAILSTONE'; t.field = {roadx: 1.5, house: [-5.4, 46]};
  t.shell(15, 289, true).foot(15, 289).display(88, 17).display(60, 444);
  // ---- the anvil: clear, over the top right. It leans downwind, its left edge is open and so is the gap between its flippers, where the warm ball comes up
  t.deck(DECK).on(1);
  t.strip([[95, 76], [289, 76], [289, 168]]).bank('anvil', [106, 90], [170, 90], 'HAIL', [0, 1]);
  t.bumper(188, 114, 1).bumper(250, 144, 1).hole('sun', 272, 92).insert('sun', 'round', 250, 104, 5, 'amber');
  t.strip([[95, 176], [95, 194]]); t.guide([[95, 194]], [104, 201]).fin([104, 201], 26, 40, 1, 'topL'); t.guide([[289, 168]], [200, 201]).fin([200, 201], 154, 40, 2, 'topR');
  t.insert('vent', 'chev', 152, 184, 8, 'amber').on(0);
  // ---- the floor at the top: a cold place at the left, and the vault, under the anvil
  t.bumper(50, 148, 1);
  t.hole('vault', 252, 210).insert('vault', 'arrow', 246, 186, 6, 'blue', -90);
  t.spin('vane', 152, 268).spin('gust', 30, 96).spin('gate', 292, 92);
  // ---- the freezer, on the left wall, and the flipper across from it
  ICE.build(t); t.strip([[15, 214], [59, 235]]); for (let k = 0; k < 3; k++) t.standup('cold', k, 86, 150 + 20 * k, [1, 0]);
  t.art.guides.push([[289, 286], [282, 293]]); t.guide([[289, 284]], [279, 300]).fin([279, 300], 154, 41, 2, 'sideR');
  t.art.guides.push([[15, 418], [22, 425]]); t.guide([[15, 416]], [25, 432]).fin([25, 432], 38, 30, 1, 'sideL');
  // ---- the ground: the house, the gulf wind, the stars in the wheat, and the south wall
  t.line(HOME.outline.map(([x, y], k) => [x, k === 2 ? y + 1.6 : k === 3 ? y - 1.4 : y]), {closed: true, r: 1.5, id: 'house', mat: 'rubber'}); t.art.house = HOME; HOME.windows.forEach((_, k) => t.lamps['win' + k] = 1);
  t.strip([[289, 400], [264, 407]]).zone('gulf', 266, 352, 288, 399).insert('gulf', 'arrow', 246, 400, 7, 'amber', -20); t.art.holes.push([276, 386]);
  [[168, 352], [204, 364], [238, 350], [206, 442], [250, 452]].forEach(([x, y], k) => t.zone('star' + k, x - 9, y - 8, x + 9, y + 8).insert('star' + k, 'star', x, y, 7.5, 'amber'));
  for (let k = 0; k < 6; k++) t.standup('heat', k, k < 3 ? 287 : 17, (k < 3 ? 440 : 455) + 17 * (k % 3), [k < 3 ? -1 : 1, 0]);
  // ---- the stone, in a line down the middle of the road: a pea a long way off, and nearer
  [.90, .70, .49, .28, .05].forEach((v, k) => t.insert('stone' + k, 'round', ROAD.RX(v, 0), ROAD.RY(v), 1.6 + 1.25 * k, k < 4 ? 'white' : 'blue'));
  for (let k = 0; k < MAX; k++) t.insert('warm' + k, 'round', 128 + 24 * k, 504, 6.8, 'amber'); t.text('WARM', 152, 516);
  t.places = [{id: 'freezer', name: 'THE FREEZER', x: 40, lamp: 'icego', idle: () => .2}, {id: 'gulf', name: 'THE GULF WIND', x: 270, lamp: 'gulf', idle: g => g.heat ? .1 : .5}, {id: 'vault', name: 'THE VAULT', x: 236, lamp: 'vault', idle: () => .2}];
  const serve = g => { lane(g); g.heat = MAX; g.cool = 0; g.frost = 0; g.up = false; g.saved = g.t + 18 };            // it is five of those before it is down from the anvil the first time
  t.start = g => { g.size = 0; g.wave = 0; g.record = 0; serve(g) };
  const heat = g => { const was = g.heat; g.heat = MAX; g.cool = 0; if (!was) { g.frost = 0; g.emit2('warm'); g.count('warmed'); g.say('WARM: IT WILL RISE') } };
  const grow = g => { if (g.size < 5) { g.size = Math.min(5, g.size + (g.twice ? 2 : 1)); g.twice = false; g.emit2('grow', g.size) } g.count('coat'); g.pts(3000); g.say('A COAT: ' + SIZE[g.size]) };
  const chill = (g, blue) => { if (!g.heat) return; g.heat--; g.cool = 0; if (blue) g.frost++; if (g.heat) return; g.emit2('cold'); if (g.frost > Math.min(2, g.size) && g.up) grow(g); else g.say(g.up ? 'NOT ICE ENOUGH' : 'COLD'); g.up = false; g.frost = 0 };
  t.tick = (g, edge, keys) => { const b = g.b, l = b.y / A; timers(g); if (b.st === 'serve') plunge(g, keys & 7); if (g.wave > 0) g.wave -= DT;
    if (b.st === 'free' && g.heat && l < HOR) { if (b.z) b.vy -= 90 * DT;
      if (!b.z && l > 176 && l < 352 && b.x > 62 && b.x < 242) { b.vy -= (740 + (b.vy > 0 ? 4 * b.vy : 0)) * DT; b.vx -= ((b.x - 152) * 34 + b.vx * 5) * DT; if (b.vy < 0 && l < 188 && Math.abs(b.x - 152) < 23) { b.z = 1; b.h = 26; b.vy = Math.min(b.vy, -250); b.vx += (g.rnd() - .5) * 200; g.emit2('top'); g.count('lift'); g.sunned = false; if (!g.up) { g.up = true; g.say('UP ON THE ANVIL') } } }
      if (!(g.wave > 0)) { g.cool += DT; if (g.cool > 3) chill(g, false) } }
    g.pv = [b.vx, b.vy]; g.mult = Math.max(1, g.size);
    const L = {}; for (let k = 0; k < MAX; k++) L['warm' + k] = k < g.heat ? (g.wave > 0 && Math.floor(g.t * 8 + k) % 3 === 0 ? .3 : 1) : 0; L.vent = g.heat ? 1 : .1; L.sun = g.sunned ? 0 : 1; for (let k = 0; k < 5; k++) L['stone' + k] = k < g.size ? 1 : 0; show(g, L) };
  const hard = (g, f) => { if (!g.heat && g.pv) { g.b.vx = g.pv[0] * f; g.b.vy = g.pv[1] * f } };
  t.rule = (g, id, n) => { const b = g.b; if (id === 'bumper') chill(g, true); if (id === 'inL' || id === 'inR') heat(g);
    if (id === 'lost') { g.size = 0; return }
    if (common(g, id, n, serve)) return;
    if (id.startsWith('ice') && id !== 'icecatch' && g.lit[id + 0]) { ICE.rule(g, id); hard(g, .45 + .1 * g.size); return }
    if (ICE.rule(g, id, g => { const s = g.size; g.made('freezer'); if (!s) { grow(g); g.say('THE ICE HOUSE: A FIRST COAT') } else { g.mult = 1; g.pts(5000 * s * s); g.count('kept'); g.say(SIZE[s] + ' IN THE FREEZER'); if (s === 5) { g.pts(250000); g.record++; g.count('record'); g.emit2('out', 5); g.say('BIGGER THAN COFFEYVILLE'); g.stormOn() } g.size = 0 } })) return;
    if (id === 'vane' || id === 'gust' || id === 'gate') { const v = Math.min(20, Math.hypot(b.vx, b.vy) / 40 | 0); g.pts(100 * v); g.emit2('spin', v) }
    else if (id === 'house') { g.pts(g.heat ? 200 : 1000); g.emit2('knock'); g.count('roof');
      if (!g.heat) { const k = [0, 1, 2, 3, 4].filter(k => g.lit['win' + k]); if (k.length) { g.lit['win' + k[Math.floor(g.rnd() * k.length)]] = 0; g.count('pane'); g.say('A WINDOW GONE') } if (k.length === 1) { g.pts(30000); g.say('CALL THE INSURANCE'); g.count('insurance'); g.stormOn(); g.later(2, () => { for (let k = 0; k < 5; k++) g.lit['win' + k] = 1 }) } } }
    else if (id === 'gulf') { heat(g); g.made('gulf'); g.count('gulf'); g.pts(3000); g.say('THE GULF WIND'); b.x = 276; b.y = 386 * A; g.hold(.7, q => { q.emit2('kick'); q.free(266, 380, -230, -330) }) }
    else if (id === 'vault') { if (b.st !== 'free') return; g.made('vault'); g.count('vault'); g.pts(10000); g.heat = 0; grow(g); g.say('THE VAULT: ' + SIZE[g.size]); g.emit2('grab'); g.hold(.9, q => { q.emit2('kick'); q.free(232, 158, -40 - 50 * q.rnd(), -60, 1) }) }
    else if (id === 'sun') { if (g.sunned) return; g.sunned = true; g.heat = MAX; g.cool = 0; g.up = true; g.count('sun'); g.pts(5000); g.say('OVER THE TOP: IN THE SUN'); g.emit2('grab'); g.hold(.7, q => { q.emit2('kick'); q.free(262, 90, -250, -50, 1) }) }
    else if (id === 'anvil') { const h = g.lit['anvil' + n]; if (h) chill(g, true); drop(g, 'anvil', n, 'HAIL', 3000, g => { g.pts(30000); g.say('THE ANVIL SPREADS'); g.stormOn() }) }
    else if (id.startsWith('star')) { heat(g); letters(g, 'star', +id[4], 5, g => { g.pts(8000); g.say('WARM AIR: RAIN'); g.rainOn(18) }) }
    else if (id === 'cold') { chill(g, true); letters(g, 'cold', n, 3, g => { g.pts(8000); g.twice = true; g.say('COLD FRONT: NEXT COAT IS TWO') }) }
    else if (id === 'heat') { heat(g); letters(g, 'heat', n, 6, g => { g.pts(8000); g.wave = 25; g.say('HEAT WAVE: IT STAYS WARM'); g.saved = Math.max(g.saved, g.t + 12) }) } };
  return t }
ST.hail = hail; if (node) module.exports = {hail}; else root.hail = hail;
})(typeof window !== 'undefined' ? window : globalThis);
