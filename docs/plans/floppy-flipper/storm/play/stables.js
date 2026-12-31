// SUPERCELL: four layouts to try, as data and rules for sengine.js. World pixels and lines, 320 x 640.
(function (root) {
const SF = typeof module !== 'undefined' ? require('./sengine.js') : root.SF, {A, HZ, arc} = SF, DT = 1 / HZ;
const lane = g => { const b = g.b; b.st = 'serve'; b.x = 298; b.y = 556 * A; b.vx = b.vy = 0; b.r = 8; b.hide = false; g.pull = 0; g.saved = g.t + 12; g.say('BALL ' + g.ballno) };
const plunge = (g, keys) => { const b = g.b; if (keys) { g.pull = Math.min(1, g.pull + DT / 1.1); b.y = (556 + 8 * g.pull) * A } else if (g.pull) { g.emit2('launch'); g.free(298, 550, 0, -(610 + 240 * g.pull)); g.pull = 0 } };
const lost = (g, serve) => { if (g.t < g.saved || g.extra) { if (g.t >= g.saved) g.extra--; g.count('saved'); g.say('BALL SAVED'); g.emit2('saved'); serve(g); return } g.emit('lost'); g.emit2('drain'); g.wx.storm = 0; g.strike = null; g.wx.rain = 0; if (++g.ballno > 3) { g.over = true; g.b.st = 'over'; g.say('GAME OVER') } else serve(g) };
// what every table's rules begin with. true: it was dealt with
function common(g, id, n, serve) { const b = g.b, T = g.T;
  if (id === 'drain') { lost(g, serve); return true }
  if (id === 'bumper') { g.pts(500); g.struck = [n, g.t]; g.emit2('bumper', n); return false }
  if (id === 'sling') { g.pts(100); g.emit2('sling'); return true }
  if (id === 'outL' || id === 'outR') { if (b.vy > 0) { g.count('out'); if (g.lit[id] && !g.wx.rain) g.pts(25000); return g.ditch(id === 'outR') } return true }
  if (id === 'inL' || id === 'inR') { g.lit[id] = 1; g.pts(1000); if (g.lit.inL && g.lit.inR) { g.lit.inL = g.lit.inR = 0; g.lit.outL = g.lit.outR = 1; g.pts(5000) } return true }
  return false }
// drop targets: down one; all of them: `all`, and they come up again
function drop(g, id, n, word, each, all) { if (!g.lit[id + n]) return; g.lit[id + n] = 0; for (const w of g.T.walls) if (w.id === id && w.n === n) w.on = false; g.pts(each); g.emit2('drop', n); g.count(id);
  if (![...word].some((_, k) => g.lit[id + k])) { all(g); g.later(1.2, () => { [...word].forEach((_, k) => g.lit[id + k] = 1); g.set(id, true) }) } }
function letters(g, id, n, k, all) { if (g.lit[id + n]) { g.pts(300); return } g.lit[id + n] = 1; g.pts(2000); g.emit2('lamp', n); if (Array.from({length: k}, (_, i) => g.lit[id + i]).every(x => x)) { for (let i = 0; i < k; i++) g.lit[id + i] = 0; all(g) } }
SF.Game.prototype.later = function (s, f) { (this.q ??= []).push([this.t + s, f]) };
const timers = g => { if (g.q) g.q = g.q.filter(([t, f]) => g.t < t || (f(), false)); if (g.t - (g.msgt || 0) > 2.6) g.msg = '' };
const show = (g, L) => { for (const k in L) g.lit[k] = L[k]; g.lit.rain = g.wx.rain ? 1 : 0; g.lit.bolt = g.wx.storm ? 1 : 0; g.lit.again = g.t < g.saved || g.extra ? 1 : 0; for (const p of g.T.places) if (p.lamp) g.lit[p.lamp] = g.strike && g.strike.q === p ? (Math.floor(g.t * (g.strike.t < 2 ? 12 : 6)) % 2 ? 1 : .15) : p.idle?.(g) ?? 0 };

// ---- THE RIDE: round the storm, a turn a plate. In front from left to right, behind it back. A flipper key lets go of the ball
const DRUM = {x: 150, y: 338, up: 27, w: [80, 88, 94, 98, 98]};
function ride(g, top) { g.b.st = 'ride'; g.r = {a: Math.PI * .5, n: 0, top}; g.count('ride'); g.say('UPDRAFT ' + top) }
function riding(g, edge, out) { const r = g.r, b = g.b; r.a += DT * 2 * Math.PI / 1.55; const turn = (r.a - Math.PI * .5) / (2 * Math.PI), lv = Math.min(4, turn), i = Math.min(3, Math.floor(lv)), w = DRUM.w[i] + (DRUM.w[i + 1] - DRUM.w[i]) * (lv - i), c = -Math.cos(r.a), s = Math.sin(r.a);
  const y0 = g.T.ridey ?? DRUM.y; b.x = DRUM.x + w * c; b.y = (y0 - DRUM.up * turn + 9 * s) * A; b.hide = s < -.05; b.r = 8 + s; if (Math.floor(turn) > r.n) { r.n = Math.floor(turn); g.pts(1000 * r.n); g.emit2('turn', r.n) }
  if (edge & 3 && turn > .3) { const d = edge & 1 ? -1 : 1, x = b.hide ? DRUM.x + d * w : b.x; b.hide = false; b.r = 8; g.emit2('letgo'); g.count('letgo'); g.pts(500 * (1 + r.n)); g.free(x, b.y / A, d * (210 + 25 * turn), -170 - 45 * turn); return }
  if (turn >= r.top) { b.hide = false; b.r = 8; out(g, r.top) } }

// ================================================================================================= 1. ROUND THE STORM
function round(B) { const t = new B('round', 640); t.title = 'ROUND THE STORM';
  t.shell(15, 289, true).foot(15, 289).display(88, 17).display(88, 436);
  for (const x of [92, 122, 152, 182, 212]) t.divider(x, 82, 104);
  for (let k = 0; k < 4; k++) t.zone('cape' + k, 95 + 30 * k, 90, 119 + 30 * k, 98).insert('cape' + k, 'round', 107 + 30 * k, 116, 6.4, 'blue').text('CAPE'[k], 107 + 30 * k, 127, 1);
  t.bumper(92, 158, 0).bumper(212, 158, 1).bumper(152, 192, 2);
  // the two orbits: their mouths lie where a main flipper's best shot goes, 26 degrees off upright
  t.strip([...arc(67, 186, 24, 215, 180, 5), [43, 344]]).post(43, 348).strip([...arc(237, 186, 24, 325, 360, 5), [261, 344]]);
  t.spin('spinL', 29, 236).spin('spinR', 275, 236).insert('orbL', 'arrow', 29, 370, 8, 'red', -90).insert('orbR', 'arrow', 275, 366, 8, 'red', -90);
  // the inflow, under the middle of the storm
  t.hole('inflow', 152, 384); for (let k = 0; k < 3; k++) t.insert('in' + k, 'chev', 152, 421 - 9 * k, 9, 'amber'); t.text('INFLOW', 152, 370, 1);
  // a flipper hung on the end of the right orbit, over the storm, and what it plays at: the house's shutters, on the other rail
  t.fin([257, 352], 154, 38, 2, 'mid'); for (let k = 0; k < 3; k++) t.standup('barn', k, 47, 222 + 26 * k, [1, 0]);
  // warm air: stars in the open field under the storm
  for (let k = 0; k < 4; k++) { const x = 86 + 44 * k, y = 300 + [10, -6, -6, 10][k]; t.zone('warm' + k, x - 9, y - 8, x + 9, y + 8).insert('warm' + k, 'star', x, y, 7.5, 'amber') }
  t.bank('shear', [285, 392], [285, 462], 'SHEAR', [-1, 0]);
  t.strip([[15, 394], [31, 398]]).strip([[15, 440], [38, 432]]).hole("cellar", 25, 421).insert('cell', 'arrow', 50, 426, 7, 'green', 200);
  for (let k = 0; k < 5; k++) { const a = (-60 + 30 * k) * Math.PI / 180; t.insert('plate' + k, 'round', 152 + 50 * Math.sin(a), 526 - 22 * Math.cos(a), 7, k < 4 ? 'white' : 'amber').text(String(k + 1), 152 + 50 * Math.sin(a), 526 - 22 * Math.cos(a), 2) }
  t.text('UPDRAFT', 152, 520, 1);
  t.places = [{id: 'orbL', name: 'LEFT ORBIT', x: 29, lamp: 'orbL', idle: g => .0}, {id: 'orbR', name: 'RIGHT ORBIT', x: 275, lamp: 'orbR'}, {id: 'inflow', name: 'THE INFLOW', x: 152, lamp: 'in2', idle: g => Math.floor(g.t * 6) % 4 === 2 ? 1 : .1}, {id: 'cellar', name: 'THE CELLAR', x: 50, lamp: 'cell', idle: () => .3}];
  t.start = g => { g.heat = 1; g.heatn = 0; lane(g) };
  const warm = (g, n) => { g.heatn += n; while (g.heat < 5 && g.heatn >= 8) { g.heatn -= 8; g.heat++; g.say('STORM ' + g.heat); g.emit2('grow', g.heat) } };
  t.tick = (g, edge, keys) => { const b = g.b; timers(g); if (b.st === 'serve') plunge(g, keys & 7);
    if (b.st === 'ride') riding(g, edge, (g, top) => { g.free(150, 176, (g.rnd() - .5) * 160, -330); g.pts(5000 * top); g.say(top > 4 ? 'OUT OF THE ANVIL' : 'THROWN OUT'); g.emit2('out', top); if (top > 4) { g.count('anvil'); g.heat = 2; g.heatn = 0; g.mult = Math.min(4, g.mult + 1) } });
    const L = {}; for (let k = 0; k < 5; k++) L['plate' + k] = k < g.heat ? 1 : 0; for (let k = 0; k < 2; k++) L['in' + k] = Math.floor(g.t * 6) % 4 === k ? 1 : .1; show(g, L);
    if (edge & 3 && b.st === 'free') { const c = [0, 1, 2, 3].map(k => g.lit['cape' + k]), d = edge & 1 ? 1 : 3; c.forEach((_, k) => g.lit['cape' + k] = c[(k + d) % 4]) } };
  t.rule = (g, id, n) => { const b = g.b; if (id === 'bumper') warm(g, 1); if (common(g, id, n, lane)) return;
    if (id.startsWith('cape')) letters(g, 'cape', +id[4], 4, g => { g.say('CAPE: MORE FUEL'); g.rainOn(); warm(g, 8) });
    else if (id === 'spinL' || id === 'spinR') { const v = Math.min(20, Math.abs(b.vy) / 40 | 0); g.pts(100 * v); warm(g, v / 6); g.emit2('spin', v); if (b.vy < 0) { g.made(id === 'spinL' ? 'orbL' : 'orbR'); g.count('orbit') } }
    else if (id === 'inflow') { g.made('inflow'); ride(g, g.heat) }
    else if (id === 'cellar') { g.made('cellar'); g.pts(3000); g.say('IN THE CELLAR'); g.count('cellar'); g.hold(.8, q => { q.emit2('kick'); q.free(36, 420, 300, -130) }) }
    else if (id === 'shear') drop(g, 'shear', n, 'SHEAR', 2000, g => { g.say('SHEAR'); g.stormOn(); g.pts(20000) });
    else if (id.startsWith('warm')) { letters(g, 'warm', +id[4], 4, g => { g.pts(8000); g.say('WARM AIR'); warm(g, 8) }); warm(g, .5) }
    else if (id === 'barn') letters(g, 'barn', n, 3, g => { g.pts(10000); g.saved = Math.max(g.saved, g.t + 10); g.say('BOARDED UP: BALL SAVE') }) };
  return t }

// ================================================================================================= 2. COUNTY ROAD
// the road goes INTO the picture: a ball that takes it gets smaller, and how far it gets is how hard it was hit
function road(B) { const t = new B('road', 640); t.ridey = 300; t.title = 'COUNTY ROAD';
  t.shell(15, 289, true).foot(15, 289).display(88, 17).display(24, 436);
  // the horseshoe
  t.strip([...arc(66, 150, 24, 215, 180, 5), [42, 232]]).post(42, 236).strip([...arc(238, 150, 24, 325, 360, 5), [262, 236]]).post(262, 240);
  t.spin('spinL', 29, 190).insert('orbL', 'arrow', 29, 262, 8, 'red', -90);
  // three in line, one behind another, and the eye behind them
  t.strip([[132, 118], [132, 224]]).post(132, 228).strip([[172, 118], [172, 224]]).post(172, 228).strip([[132, 118], [143, 104], [161, 104], [172, 118]]);
  for (let k = 0; k < 3; k++) t.bank('line' + k, [137, 208 - 24 * k], [167, 208 - 24 * k], 'EYE'[k], [0, 1]); t.hole('eye', 152, 126).insert('eye', 'arrow', 152, 246, 8, 'amber', -90);
  t.bumper(86, 122, 0).bumper(218, 122, 1).bumper(86, 184, 2);
  // the house stands on the field, solid, and there is a yard behind it
  t.band([[50, 362], [62, 345], [92, 345], [104, 358], [104, 395], [50, 395]]); t.zone('yard', 17, 352, 41, 362).insert('yard', 'arrow', 30, 412, 7, 'green', -90);
  // the road's mouth
  t.zone('mouth', 160, 432, 208, 440); for (let k = 0; k < 5; k++) { const y = 424 - [0, 13, 24, 33, 40][k], f = (y - 372) / 58; t.insert('mile' + k, 'round', 152 + 32 * f + (k % 2 ? 1 : -1) * 0, y, 1.6 + 4.6 * f, k < 4 ? 'white' : 'amber') }
  for (let k = 0; k < 3; k++) { const x = 214 + 18 * (k - 1), y = 300 + 26 * k; t.zone('crop' + k, x - 9, y - 8, x + 9, y + 8).insert('crop' + k, 'star', x, y, 7.5, 'amber') }
  // the mailboxes, and the flipper that plays across to the house
  for (let k = 0; k < 4; k++) t.standup('mail', k, 287, 386 + 20 * k, [-1, 0]); t.art.guides.push([[289, 318], [283, 325]]); t.guide([[289, 316]], [279, 332]).fin([279, 332], 154, 38, 2, 'mid');
  for (let k = 0; k < 4; k++) t.insert('miles' + k, 'round', 116 + 24 * k, 508, 6.4, 'amber').text(['25', '50', '75', '99'][k], 116 + 24 * k, 508, 2); t.text('MILES', 152, 520, 1);
  t.places = [{id: 'orbL', name: 'LEFT LOOP', x: 29, lamp: 'orbL'}, {id: 'eye', name: 'THE EYE', x: 152, lamp: 'eye', idle: () => .15}, {id: 'road', name: 'THE ROAD', x: 180, lamp: 'mile4', idle: () => .2}, {id: 'yard', name: 'THE BACK YARD', x: 60, lamp: 'yard', idle: () => .3}];
  t.start = g => { g.far = 0; g.miles = 0; lane(g) };
  const Y = z => 372 + 58 / (1 + z), X = y => 152 + 32 * (y - 372) / 58;                       // z: how far along, 0 at the mouth
  t.tick = (g, edge, keys) => { const b = g.b; timers(g); if (b.st === 'serve') plunge(g, keys & 7);
    if (b.st === 'road') { const o = g.o; o.v -= (o.v > 0 ? 5 : 2.6) * DT; o.z += o.v * DT; const y = Y(o.z), m = Math.min(5, Math.floor(o.z / .95 + .3)); b.y = y * A; b.x = X(y); b.r = Math.max(2.2, 8 * (y - 372) / 58 + 1.2);
      if (m > o.m) { o.m = m; g.pts(1000 * m); g.emit2('mile', m); g.lit['mile' + (m - 1)] = 1 }
      if (o.z > 4.7) { g.say('INTO THE STORM'); g.count('far'); g.miles++; g.pts(25000); g.emit2('grow', 5); if (g.miles % 2 === 0) g.stormOn(); else g.rainOn(); ride(g, 3 + (g.miles > 2 ? 2 : 0)); for (let k = 0; k < 5; k++) g.lit['mile' + k] = 0 }
      else if (o.z <= 0 && o.v < 0) { b.r = 8; g.say('MILE ' + o.m); g.free(184, 446, 20 + 40 * g.rnd(), 150); for (let k = 0; k < 5; k++) g.lit['mile' + k] = 0 } }
    if (b.st === 'ride') riding(g, edge, (g, top) => { g.free(150, 224, (g.rnd() < .5 ? -1 : 1) * (120 + 60 * g.rnd()), -240); g.pts(5000 * top); g.say('THROWN OUT'); g.emit2('out', top) });
    const L = {}; for (let k = 0; k < 4; k++) L['miles' + k] = k < g.miles % 5 ? 1 : 0; const m4 = g.lit.mile4; show(g, L); if (b.st === 'road' && !g.strike) g.lit.mile4 = m4 > .5 ? 1 : 0 };
  t.rule = (g, id, n) => { const b = g.b; if (common(g, id, n, lane)) return;
    if (id === 'mouth') { if (b.vy < -150) { g.made('road'); g.count('road'); g.o = {z: .02, v: -b.vy / 100, m: 0}; b.st = 'road'; g.emit2('road') } }
    else if (id === 'spinL' || id === 'spinR') { const v = Math.min(20, Math.abs(b.vy) / 40 | 0); g.pts(100 * v); g.emit2('spin', v); if (b.vy < 0) { g.made(id === 'spinL' ? 'orbL' : 'orbR'); g.count('orbit') } }
    else if (id.startsWith('line')) { const k = +id[4]; if (g.lit[id + 0]) { g.lit[id + 0] = 0; g.set(id, false); g.pts(3000 * (k + 1)); g.emit2('drop', k); g.count('line'); g.say('EYE'.slice(0, k + 1)) } }
    else if (id === 'eye') { g.made('eye'); g.count('eye'); g.pts(20000); g.say('THE EYE'); g.mult = Math.min(4, g.mult + 1); g.hold(.9, q => { for (let k = 0; k < 3; k++) { q.lit['line' + k + 0] = 1; q.set('line' + k, true) } q.set('line0', false); q.set('line1', false); q.set('line2', false); q.free(152, 128, 0, 240); q.later(.9, () => { for (let k = 0; k < 3; k++) q.set('line' + k, true) }) }) }
    else if (id.startsWith('crop')) letters(g, 'crop', +id[4], 3, g => { g.pts(6000); g.say('HARVEST'); g.rainOn(18) });
    else if (id === 'yard') { if (b.vy < 0) { g.made('yard'); g.count('yard'); g.pts(4000); g.say('ROUND THE BACK'); if (g.t < g.saved) g.saved += 4 } }
    else if (id === 'band') { g.pts(200); g.emit2('knock') }
    else if (id === 'mail') letters(g, 'mail', n, 4, g => { g.pts(15000); g.say('YOU HAVE MAIL'); g.saved = Math.max(g.saved, g.t + 12) }) };
  return t }

// ================================================================================================= 3. CROSSWIND
// no shooter lane: the storm lets the ball down. The wind blows across the open field, one way and then the other, and every shot bends
function wind(B) { const t = new B('wind', 640); t.title = 'CROSSWIND'; const c = 160;
  t.shell(15, 305, false).foot(15, 305).display(96, 17).display(96, 436);
  // six targets in a bow, and three bumpers behind them
  const P = k => { const a = (152 - 124 * k / 6) * Math.PI / 180; return [c + 84 * Math.cos(a), 92 + 84 * Math.sin(a) / A] }; [...'KANSAS'].forEach((ch, k) => { const a = P(k), b = P(k + 1), m = Math.hypot((a[0] + b[0]) / 2 - c, ((a[1] + b[1]) / 2 - 92) * A); t.bank('ks' + k, a, b, ch, [((a[0] + b[0]) / 2 - c) / m, ((a[1] + b[1]) / 2 - 92) * A / m]) });
  t.post(...P(0)).post(...P(6)).bumper(122, 96, 0).bumper(198, 96, 1).bumper(160, 122, 2);
  // the walls: two flippers, half way up, and two pockets over them
  for (const s of [0, 1]) { const m = x => s ? 320 - x : x; t.art.guides.push([[m(15), 416], [m(22), 423]]); t.guide([[m(15), 414]], [m(25), 430]).fin([m(25), 430], s ? 154 : 26, 42, s ? 2 : 1, s ? 'midR' : 'midL');
    t.strip([[m(15), 374], [m(38), 381]]).hole(s ? 'silo' : 'cellar', m(26), 364).insert(s ? 'silo' : 'cell', 'arrow', m(54), 366, 7, s ? 'amber' : 'green', s ? -20 : 200);
    for (let k = 0; k < 3; k++) t.standup(s ? 'post' : 'barn', k, m(17), 222 + 26 * k, [s ? -1 : 1, 0]) }
  // stars in the wheat
  [...'WHEAT'].forEach((ch, k) => { const x = 80 + 40 * k, y = 330 + (k % 2 ? 16 : 0); t.zone('wheat' + k, x - 9, y - 8, x + 9, y + 8).insert('wheat' + k, 'star', x, y, 7.5, 'amber') });
  // the windmill: what goes by turns it
  for (const s of [0, 1]) { const x = s ? 232 : 88; t.zone('mill', x - 17, 238, x + 17, 268).insert('mill' + s, 'round', x, 253, 12, 'white') } t.text('WINDMILL', 232, 272);
  for (let k = 0; k < 5; k++) t.insert('sock' + k, 'arrow', 120 + 20 * k, 508, 6.5, k === 2 ? 'white' : 'blue', k < 2 ? 180 : k > 2 ? 0 : -90); t.text('WIND', 160, 520, 1);
  t.places = [{id: 'cellar', name: 'THE CELLAR', x: 50, lamp: 'cell', idle: () => .3}, {id: 'silo', name: 'THE SILO', x: 270, lamp: 'silo', idle: () => .3}, {id: 'mill', name: 'THE WINDMILL', x: 160, lamp: 'mill1', idle: g => g.spin > 0 ? .6 : .15}];
  const W = g => g.t < (g.calm || 0) ? 0 : 185 * Math.sin(2 * Math.PI * g.t / 17) * (1 + .25 * Math.sin(g.t * 2.3)) * (g.wx.storm ? 1.35 : 1);
  t.wind = (g, x, y) => y > 150 && y < 470 ? W(g) : 0; t.W = W;
  const serve = g => { const b = g.b; b.st = 'serve'; b.vx = b.vy = 0; b.r = 8; b.hide = false; g.ts = g.t; g.saved = g.t + 14; g.say('BALL ' + g.ballno) };
  t.start = g => { g.spin = 0; g.ks = 0; serve(g) };
  const open = g => { for (let k = 0; k < 6; k++) { g.lit['ks' + k + 0] = 1; g.set('ks' + k, true) } };
  t.tick = (g, edge, keys) => { const b = g.b; timers(g); const w = W(g);
    if (b.st === 'serve') { b.x = c + 86 * Math.sin((g.t - g.ts) * 1.7); b.y = 206 * A; if (edge) { g.emit2('letgo'); g.free(b.x, 208, 0, 30); g.saved = g.t + 12 } }
    if (g.spin > 0) { g.spin -= DT; g.tick = (g.tick || 0) + DT * Math.abs(w) / 25; if (g.tick > 1) { g.tick = 0; g.pts(300); g.emit2('spin', 4) } }
    const L = {mill0: g.spin > 0 ? 1 : .15}, s = Math.round(w / 75); for (let k = 0; k < 5; k++) L['sock' + k] = k === 2 ? (s === 0 ? 1 : .1) : s && Math.sign(k - 2) === Math.sign(s) && Math.abs(k - 2) <= Math.abs(s) ? 1 : 0; show(g, L) };
  t.rule = (g, id, n) => { const b = g.b, up = b.vx * W(g) < -2000 ? 2 : 1; if (common(g, id, n, serve)) return;                      // up: it was struck against the wind
    if (id.startsWith('ks')) { const k = +id[2]; if (!g.lit[id + 0]) return; g.lit[id + 0] = 0; g.set(id, false); g.pts(2500 * up); g.emit2('drop', k); g.count('kansas'); if (up > 1) { g.say('INTO THE WIND X2'); g.count('upwind') } if (![0, 1, 2, 3, 4, 5].some(k => g.lit['ks' + k + 0])) { g.ks++; g.count('all6'); g.pts(40000); g.say('KANSAS'); g.mult = Math.min(4, g.mult + 1); g.ks % 2 ? g.stormOn() : g.rainOn(); g.later(6, () => open(g)) } }
    else if (id.startsWith('wheat')) letters(g, 'wheat', +id[5], 5, g => { g.pts(12000); g.say('HARVEST'); g.rainOn() });
    else if (id === 'mill') { g.made('mill'); g.spin = 6; g.count('mill'); g.pts(1000 * up); g.emit2('spin', 9) }
    else if (id === 'cellar' || id === 'silo') { g.made(id); g.count(id); g.pts(4000 * up); g.say(id === 'silo' ? 'THE SILO' : 'IN THE CELLAR'); if (id === 'cellar') g.calm = g.t + 6; g.hold(.8, q => { q.emit2('kick'); q.free(id === 'silo' ? 278 : 42, 358, id === 'silo' ? -240 : 240, -230) }) }
    else if (id === 'barn' || id === 'post') letters(g, id, n, 3, g => { g.pts(8000); g.say('BOARDED UP: BALL SAVE'); g.saved = Math.max(g.saved, g.t + 10) }) };
  return t }

// ================================================================================================= 4. ABOVE THE WEATHER
// two storeys with the storm between them. What goes into the cloud goes through it, and only its own light says where it is
function above(B) { const t = new B('above', 640); t.title = 'ABOVE THE WEATHER';
  t.shell(15, 289, true).foot(15, 289).display(88, 17).display(88, 436);
  // upstairs: a small table on top of the cloud
  t.art.guides.push([[43, 170], [86, 188]], [[261, 170], [218, 188]]); t.guide([[43, 170]], [96, 192]).guide([[261, 170]], [208, 192]); t.fin([96, 192], 24, 34, 1, 'topL').fin([208, 192], 156, 34, 2, 'topR');
  t.bumper(64, 104, 0).bumper(240, 104, 1); t.bank('sun', [118, 84], [186, 84], 'SUNNY', [0, 1]); t.zone('starL', 88, 134, 104, 148).zone('starM', 144, 126, 160, 140).zone('starR', 200, 134, 216, 148); ['L', 'M', 'R'].forEach((s, k) => t.insert('star' + k, 'star', 96 + 56 * k, 141 - (k === 1 ? 8 : 0), 8, 'amber'));
  // the ways up at the sides
  t.strip([[43, 170], [43, 344]]).post(43, 348).strip([[261, 170], [261, 344]]).post(261, 348); t.spin('spinL', 29, 262).spin('spinR', 275, 262).insert('orbL', 'arrow', 29, 372, 8, 'red', -90).insert('orbR', 'arrow', 275, 372, 8, 'red', -90);
  // the storm's foot, all of it, in five
  t.zone('base', 47, 330, 257, 350); for (let k = 0; k < 5; k++) t.insert('foot' + k, 'chev', 72 + 40 * k, 364, 8, 'blue');
  t.bank('hail', [285, 418], [285, 480], 'HAIL', [-1, 0]); t.strip([[15, 418], [34, 422]]).strip([[15, 454], [36, 447]]).hole('cellar', 25, 436).insert('cell', 'arrow', 50, 442, 7, 'green', 200);
  for (let k = 0; k < 5; k++) t.insert('up' + k, 'round', 104 + 24 * k, 508, 6.4, k < 4 ? 'white' : 'amber').text(String(k + 1), 104 + 24 * k, 508, 2); t.text('TRIPS UP', 152, 520, 1);
  t.places = [{id: 'orbL', name: 'LEFT WAY UP', x: 29, lamp: 'orbL'}, {id: 'orbR', name: 'RIGHT WAY UP', x: 275, lamp: 'orbR'}, {id: 'cellar', name: 'THE CELLAR', x: 50, lamp: 'cell', idle: () => .3}, {id: 'gate', name: 'THE GATE', x: 152, lamp: 'foot2', idle: g => g.gate === 2 ? 1 : .1}];
  t.start = g => { g.gate = 2; g.trips = 0; lane(g) };
  const into = (g, up) => { const b = g.b; b.st = 'cloud'; b.hide = true; g.c = {t: up ? 1.0 + g.rnd() * .5 : .9 + g.rnd() * .5, up, x: b.x, y: b.y / A, v: (g.rnd() - .5) * 160}; g.count('cloud'); g.emit2('cloud') };
  t.tick = (g, edge, keys) => { const b = g.b; timers(g); if (b.st === 'serve') plunge(g, keys & 7); g.gate = [0, 1, 2, 3, 4, 3, 2, 1][Math.floor(g.t / 1.6) % 8];
    if (b.st === 'free' && b.y / A > 212 && b.y / A < 326 && b.x > 47 && b.x < 257 && b.vy > 0) into(g, false);
    if (b.st === 'cloud') { const q = g.c; q.t -= DT; q.v += ((keys & 2 ? 260 : 0) - (keys & 1 ? 260 : 0)) * DT; q.x += q.v * DT; if (q.x < 62 || q.x > 242) { q.v *= -.6; q.x = Math.max(62, Math.min(242, q.x)) } const to = q.up ? 214 : 340; q.y += (to - q.y) * DT / Math.max(.05, q.t); b.x = q.x; b.y = q.y * A;
      if (q.t <= 0) { b.hide = false; if (q.up) { g.free(152, 176, (g.rnd() - .5) * 220, -300); g.trips++; g.count('up'); g.pts(10000); g.say('ABOVE THE WEATHER'); g.emit2('out', 3); if (g.trips % 5 === 0) { g.pts(50000); g.mult = Math.min(4, g.mult + 1) } } else { g.free(q.x, 344, q.v * .5, 90); g.emit2('letgo') } } }
    const L = {}; for (let k = 0; k < 5; k++) { L['up' + k] = k < g.trips % 5 || (g.trips && g.trips % 5 === 0) ? 1 : 0; L['foot' + k] = k === g.gate ? 1 : .1 } show(g, L) };
  t.rule = (g, id, n) => { const b = g.b; if (common(g, id, n, lane)) return;
    if (id === 'base') { if (b.vy < 0) { const k = Math.max(0, Math.min(4, Math.round((b.x - 68) / 42))); if (k === g.gate) { g.made('gate'); g.count('gate'); g.say('THE GATE IS OPEN'); into(g, true) } else { g.pts(1000); into(g, false) } } }
    else if (id === 'spinL' || id === 'spinR') { const v = Math.min(20, Math.abs(b.vy) / 40 | 0); g.pts(100 * v); g.emit2('spin', v); if (b.vy < 0) { g.made(id === 'spinL' ? 'orbL' : 'orbR'); g.count('orbit') } }
    else if (id === 'sun') drop(g, 'sun', n, 'SUNNY', 3000, g => { g.say('SUNNY UP HERE'); g.pts(40000); g.stormOn() });
    else if (id === 'hail') drop(g, 'hail', n, 'HAIL', 2000, g => { g.say('HAIL'); g.pts(15000); g.rainOn() });
    else if (id.startsWith('star')) letters(g, 'star', 'LMR'.indexOf(id[4]), 3, g => { g.pts(15000); g.say('STARS OUT') });
    else if (id === 'cellar') { g.made('cellar'); g.pts(3000); g.say('IN THE CELLAR'); g.count('cellar'); g.saved = Math.max(g.saved, g.t + 6); g.hold(.8, q => { q.emit2('kick'); q.free(36, 436, 300, -130) }) } };
  return t }

const api = {round, road, wind, above};
Object.defineProperty(api, 'kit', {value: {lane, plunge, common, drop, letters, timers, show, ride, riding}});             // what a later table takes from here
if (typeof module !== 'undefined') module.exports = api; else root.STABLES = api;
})(typeof window !== 'undefined' ? window : globalThis);
