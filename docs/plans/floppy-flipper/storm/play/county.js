// COUNTY ROAD, second version: the layout and the rules. World pixels and lines, 320 x 640. stables.js has the four it came from.
//   upstairs   the top third is a table of its own, with flippers on the walls; what falls between them is not lost, it is downstairs
//   the road   runs into the picture. A key changes rut, and things lie in the ruts: the ball takes what it meets
//   the house  is solid. In at the back, through the rooms, out at the front door
(function (root) {
const SF = typeof module !== 'undefined' ? require('./sengine.js') : root.SF, ST = typeof module !== 'undefined' ? require('./stables.js') : root.STABLES, {A, HZ} = SF, DT = 1 / HZ, {lane, plunge, common, drop, letters, timers, show, ride, riding} = ST.kit;
const HOME = typeof module !== 'undefined' ? require('./house.json') : root.HOUSE;
const JOBS = ['road', 'eye', 'home', 'jet', 'mail'];
// the road: t 0 at its mouth to 1 at the storm. y, x of a rut (-1, 1), and how big a thing is there
const RY = t => 436 - 60 * Math.pow(t, .82), RS = t => (RY(t) - 366) / 70, RX = (t, u) => { const d = (RY(t) - 372) * A, y = 285 * 3.6 / d; return 152 + d * (1.5 + .9 * Math.sin(y * .035) * Math.min(1, y / 30) + .62 * u) / 3.6 };      // the road of ../photo/field.py, to the pixel
const SPOTS = [.2, .4, .6, .8];
function county(B) { const t = new B('county', 640); t.title = 'COUNTY ROAD'; t.ridey = 296;
  t.shell(15, 289, true).foot(15, 289).display(88, 17).display(24, 436);
  // ---- upstairs. The lane in the middle of it is played from below: three in line, and the eye that grabs
  t.strip([[99, 112], [99, 228]]).post(99, 232).strip([[143, 112], [143, 228]]).post(143, 232).strip([[99, 112], [109, 99], [133, 99], [143, 112]]);
  for (let k = 0; k < 3; k++) t.bank('line' + k, [104, 212 - 24 * k], [138, 212 - 24 * k], 'EYE'[k], [0, 1]); t.hole('eye', 121, 128).insert('eye', 'arrow', 121, 252, 8, 'amber', -90);
  t.bumper(58, 128, 0).bumper(194, 132, 1).bumper(248, 158, 2); t.bank('sun', [172, 88], [234, 88], 'SUN', [0, 1]);
  for (let k = 0; k < 3; k++) { t.standup('west', k, 96, 152 + 26 * k, [-1, 0]); t.standup('east', k, 146, 140 + 26 * k, [1, 0]) }
  t.zone('jet', 110, 74, 134, 96).insert('jetW', 'arrow', 78, 88, 6.5, 'blue', 0).insert('jetE', 'arrow', 158, 100, 6.5, 'blue', 180);
  for (const s of [0, 1]) { const m = x => s ? 304 - x : x; t.art.guides.push([[m(15), 277], [m(22), 284]]); t.guide([[m(15), 275]], [m(25), 291]).fin([m(25), 291], s ? 154 : 26, 41, s ? 2 : 1, s ? 'sideR' : 'sideL') }
  // ---- between: warm air under the storm
  for (let k = 0; k < 3; k++) { const x = 104 + 48 * k, y = 318 - (k === 1 ? 14 : 0); t.zone('warm' + k, x - 9, y - 8, x + 9, y + 8).insert('warm' + k, 'star', x, y, 7.5, 'amber') }
  // ---- the house, and the yard behind it
  t.line(HOME.outline, {closed: true, r: 1.5, id: 'house'}); t.art.house = HOME; HOME.windows.forEach((_, k) => t.lamps['win' + k] = 0);
  t.strip([[15, 396], [33, 402]]).zone('yard', 17, 358, 42, 398).insert('yard', 'arrow', 34, 424, 7, 'green', -90);
  // ---- the road, and the culvert under it that comes out upstairs
  t.zone('mouth', 167, 432, 212, 440); SPOTS.concat(1).forEach((v, k) => t.insert('mile' + k, 'round', RX(v - .1, 3.5), RY(v - .1), 1.5 + 3.4 * RS(v - .1), k < 4 ? 'white' : 'amber'));
  t.strip([[289, 416], [266, 423]]).zone('culvert', 265, 364, 288, 416).insert('culv', 'arrow', 248, 412, 7, 'blue', -20); t.art.holes.push([277, 403], [268, 106], [27, 384]);
  for (let k = 0; k < 4; k++) t.standup('mail', k, 287, 438 + 17 * k, [-1, 0]);
  JOBS.forEach((j, k) => t.insert('job' + k, 'round', 104 + 24 * k, 506, 6.8, 'amber').text(['ROAD', 'EYE', 'HOME', 'JET', 'MAIL'][k], 104 + 24 * k, 517));
  t.places = [{id: 'road', name: 'THE ROAD', x: 180, lamp: 'mile0', idle: () => .15}, {id: 'eye', name: 'THE EYE', x: 122, lamp: 'eye', idle: () => .15}, {id: 'home', name: 'THE HOUSE', x: 60, lamp: 'yard', idle: () => .2}, {id: 'culvert', name: 'THE CULVERT', x: 270, lamp: 'culv', idle: () => .2}];
  t.start = g => { g.job = [0, 0, 0, 0, 0]; g.jets = 0; g.home = 1; g.chase = 0; g.vans = 0; stock(g); g.weed = null; g.weedat = 9; lane(g) };
  // three things lie on the road at a time. van: the chasers, who go where the storm is. cow: she stands there. can: petrol
  const stock = g => { const s = [0, 1, 2, 3].sort(() => g.rnd() - .5), r = () => g.rnd() < .5 ? -1 : 1; g.things = [{k: 'van', s: s[0], rut: r()}, {k: 'cow', s: s[1], rut: r()}, {k: 'can', s: s[2], rut: r()}] };
  const did = (g, k) => { g.pts(g.job[k] ? 2000 : 10000); if (!g.job[k]) { g.job[k] = 1; g.emit2('lamp', k); if (g.job.every(x => x)) { g.job = [0, 0, 0, 0, 0]; g.chase = 30; g.count('intercept'); g.say('INTERCEPT: ALL X3'); g.emit2('grow', 5); g.stormOn() } } };
  t.tick = (g, edge, keys) => { const b = g.b; timers(g); if (b.st === 'serve') plunge(g, keys & 7);
    if (b.st === 'free') { if (b.y / A < 270) g.up = (g.up || 0) + DT; if (g.chase > 0) { g.chase -= DT; if (g.chase <= 0) { g.chase = 0; g.say('IT GOT AWAY') } } }
    if (b.st === 'road') { const o = g.o, d = DT * .60; if (edge & 1) o.rut = -1; if (edge & 2) o.rut = 1; o.r += Math.sign(o.rut - o.r) * Math.min(Math.abs(o.rut - o.r), DT * 9);
      const z0 = o.z; o.v -= (o.v > 0 ? 4.6 : 3) * d; o.z += o.v * d; const u = Math.max(0, Math.min(1, o.z / 4.7)); b.y = RY(u) * A; b.x = RX(u, o.r); b.r = Math.max(2, 1 + 7 * RS(u));
      const m = Math.min(5, Math.floor(u * 5 + .5)); if (m > o.m) { o.m = m; g.pts(1000 * m); g.emit2('mile', m); g.lit['mile' + (m - 1)] = 1 }
      if (o.v > 0) for (const q of g.things) { const z = SPOTS[q.s] * 4.7; if (z0 < z && o.z >= z && Math.abs(o.r - q.rut) < 1) { q.gone = true; g.count(q.k); g.emit2(q.k);
        if (q.k === 'cow') { o.v = -2.2; g.pts(2500); g.say('MOO'); q.gone = false; q.hit = g.t } else if (q.k === 'can') { o.v += 2.4; g.pts(3000); g.say('FULL TANK') } else { g.vans++; g.pts(5000 * g.vans); g.say('CHASERS ' + (g.vans % 3 || 3) + ' OF 3'); if (g.vans % 3 === 0) { g.stormOn(); g.pts(30000) } } } }
      g.things = g.things.filter(q => !q.gone);
      if (u >= 1) { g.say('INTO THE STORM'); g.count('far'); g.pts(25000); did(g, 0); g.far = (g.far || 0) + 1; if (g.far % 2) g.rainOn(); stock(g); ride(g, 3); for (let k = 0; k < 5; k++) g.lit['mile' + k] = 0 }
      else if (o.z <= 0 && o.v < 0) { b.r = 8; if (g.msg === '') g.say('MILE ' + o.m); g.free(RX(0, o.r), 446, 40 * o.r, 150); if (g.things.length < 2) stock(g); for (let k = 0; k < 5; k++) g.lit['mile' + k] = 0 } }
    if (b.st === 'ride') riding(g, edge, (g, top) => { g.free(180, 176, 60 + 80 * g.rnd(), -260); g.pts(5000 * top); g.say('UPSTAIRS'); g.emit2('out', top) });
    if (b.st === 'rooms') { const q = g.rooms; q.t += DT; const k = Math.floor(q.t / .26); if (k !== q.k) { q.k = k; if (k < 5) g.emit2('step', k) } if (q.t > 1.75) { b.hide = false; g.emit2('door'); g.free(HOME.door[0] + 6, 404, 110 + 60 * g.rnd(), 60) } }
    // a tumbleweed, now and then
    if (g.weed) { const w = g.weed; w.t += DT; w.x += w.d * 46 * DT; w.y = 412 - Math.abs(Math.sin(w.t * 3.1)) * 7; if (w.x < 20 || w.x > 262) g.weed = null; else if (b.st === 'free' && Math.hypot(b.x - w.x, b.y - w.y * A) < 15) { g.pts(4000); g.count('weed'); g.emit2('weed'); g.say('TUMBLEWEED'); g.weed = null } } else if (g.t > g.weedat) { const d = g.rnd() < .5 ? 1 : -1; g.weed = {x: d > 0 ? 24 : 258, d, t: 0, y: 412}; g.weedat = g.t + 14 + 10 * g.rnd() }
    g.mult = g.chase > 0 ? 3 : 1;
    const L = {}; for (let k = 0; k < 5; k++) L['job' + k] = g.chase > 0 ? (Math.floor(g.t * 8 + k) % 3 === 0 ? 1 : .1) : g.job[k]; for (let k = 0; k < 5; k++) L['win' + k] = b.st === 'rooms' ? (g.rooms.k === k ? 1 : 0) : k < g.home ? 1 : 0;
    L.jetW = L.jetE = g.t - (g.jett ?? -9) < 4 ? 1 : .1; const m0 = g.lit.mile0; show(g, L); if (b.st === 'road') g.lit.mile0 = m0 > .5 ? 1 : 0 };
  t.rule = (g, id, n) => { const b = g.b; if (common(g, id, n, lane)) return;
    if (id === 'mouth') { if (b.vy < -150) { g.made('road'); g.count('road'); g.o = {z: .02, v: -b.vy / 100, m: 0, rut: b.x > 184 ? 1 : -1, r: b.x > 184 ? 1 : -1}; b.st = 'road'; g.emit2('road') } }
    else if (id.startsWith('line')) { const k = +id[4]; if (g.lit[id + 0]) { g.lit[id + 0] = 0; g.set(id, false); g.pts(3000 * (k + 1)); g.emit2('drop', k); g.count('line'); g.say(['ONE DOWN', 'TWO DOWN', 'THE EYE IS OPEN'][k]) } }
    else if (id === 'eye') { g.made('eye'); g.count('eye'); did(g, 1); g.pts(20000); g.say('THE EYE HAS IT'); g.emit2('grab'); g.hold(1.1, q => { for (let k = 0; k < 3; k++) q.set('line' + k, false); q.free(121, 132, 0, 260); q.later(.9, () => { for (let k = 0; k < 3; k++) { q.set('line' + k, true); q.lit['line' + k + 0] = 1 } }) }) }
    else if (id === 'jet') { if (Math.abs(b.vx) > 90) { g.jets = g.t - (g.jett ?? -9) < 4 ? g.jets + 1 : 1; g.jett = g.t; g.count('jet'); g.pts(2000 * g.jets); g.emit2('mile', g.jets); if (g.jets > 1) { g.say('JET STREAM X' + g.jets); did(g, 3) } } }
    else if (id === 'house') { g.pts(300); g.emit2('knock'); g.count('knock') }
    else if (id === 'yard') { g.made('home'); g.home = Math.min(5, g.home + 1); g.count('home'); did(g, 2); g.pts(3000); g.say(g.home > 4 ? 'EVERYBODY IS IN' : 'ROUND THE BACK'); if (g.home > 4) { g.home = 1; g.pts(40000); g.saved = Math.max(g.saved, g.t + 20) } b.st = 'rooms'; b.hide = true; b.x = 60; b.y = 380 * A; g.rooms = {t: 0, k: -1} }
    else if (id === 'culvert') { g.made('culvert'); g.count('culvert'); g.pts(3000); g.say('UP THE CULVERT'); b.hide = true; g.emit2('road'); g.carry([[277, 403], [268, 106]], .9, q => { q.b.hide = false; q.emit2('kick'); q.free(260, 104, -170, -60) }) }
    else if (id === 'sun') drop(g, 'sun', n, 'SUN', 3000, g => { g.say('OUT IN THE SUN'); g.pts(25000); g.stormOn() });
    else if (id === 'west' || id === 'east') letters(g, id, n, 3, g => { g.pts(12000); g.say(id === 'west' ? 'WEST WIND' : 'EAST WIND'); if (id === 'west') g.rainOn(18) });
    else if (id.startsWith('warm')) letters(g, 'warm', +id[4], 3, g => { g.pts(8000); g.say('WARM AIR'); g.rainOn(18) });
    else if (id === 'mail') letters(g, 'mail', n, 4, g => { did(g, 4); g.pts(8000); g.say('YOU HAVE MAIL'); g.saved = Math.max(g.saved, g.t + 12) }) };
  t.art.road = {spots: SPOTS.map(v => ({s: +RS(v).toFixed(3), x: [-1, 1].map(r => Math.round(RX(v, r))), y: Math.round(RY(v) + 5 * RS(v))}))}; return t }
ST.county = county; if (typeof module !== 'undefined') module.exports = {county};
})(typeof window !== 'undefined' ? window : globalThis);
