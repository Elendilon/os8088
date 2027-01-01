// SQUALL LINE: the inventive classic. One level. World pixels and lines, 320 x 640.
//   the line   is the bet. Every set you finish stands one MORE knockdown in the lane, nearer to you each time; the catch above them pays the bonus times the number that fell
//   the road   is the bonus ladder: a lamp for every ten miles. Full, it is open: drive the miles into the storm, or take them up the line
//   the mill   says how fast miles come in: one, two or three for each thing
(function (root) {
const SF = typeof module !== 'undefined' ? require('../sengine.js') : root.SF, ST = typeof module !== 'undefined' ? require('../stables.js') : root.STABLES, {A, HZ} = SF, DT = 1 / HZ, {lane, plunge, common, drop, letters, timers, show, ride, riding} = ST.kit;
const KIT = typeof module !== 'undefined' ? require('../kit.js') : root.KIT, ROAD = KIT.road(1.5), WORD = 'STORM', N = 5, FULL = 50;
// the lane leans: s runs up it, d across it, both in true units from the middle of its mouth
const LEAN = 13 * Math.PI / 180, M = [186, 304], P = (s, d = 0) => [M[0] + s * Math.sin(LEAN) + d * Math.cos(LEAN), M[1] + (-s * Math.cos(LEAN) + d * Math.sin(LEAN)) / A], SLOT = k => 20 + 29 * k, CATCH = 165, HEAD = 180, W = 23;
function squall(B) { const t = new B('squall', 640); t.title = 'SQUALL LINE'; t.field = 'fcounty'; t.ridey = 296;
  t.shell(15, 289, true).foot(15, 289).display(88, 17).display(17, 436);
  // ---- the line: one wall is the slide that feeds the doorman, a flipper hung at its foot; the other is the roof of the alley
  const piv = [P(-4, -W)[0] - 4, P(-4, -W)[1] + 4];
  t.art.guides.push([P(4, -W), P(HEAD, -W)]); t.guide([P(HEAD, -W), P(4, -W)], piv); t.fin(piv, 158, 32, 2, 'door');
  t.strip([P(HEAD, -W), P(HEAD + 10, -W + 5), [289, 131]]).strip([P(HEAD + 20, W), P(0, W)]).post(...P(-4, W));
  for (let k = 0; k < N; k++) t.bank('line' + k, P(SLOT(k), -18), P(SLOT(k), 18), WORD[k], [-Math.sin(LEAN), Math.cos(LEAN)]);
  t.hole('catch', ...P(CATCH)).insert('go', 'arrow', 163, 432, 7, 'amber', -80);
  // ---- the alley, and the anvil at its head
  t.hole('anvil', 272, 158).insert('anv', 'arrow', 254, 328, 7, 'blue', -80);
  // ---- top left: pins, as on a bagatelle, with three stars among them and a fourth on the roof of the line
  for (const [x, y] of [[62, 100], [106, 100], [150, 100], [40, 130], [84, 130], [128, 130], [172, 130], [222, 112], [40, 212], [76, 250], [209, 432], [97, 402]]) { t.art.posts.push([x, y]); t.disc(x, y, 4.2, {id: 'pin'}) }
  [[62, 131], [106, 131], [150, 131], [254, 126]].forEach(([x, y], k) => t.zone('star' + k, x - 9, y - 8, x + 9, y + 8).insert('star' + k, 'star', x, y, 7.5, 'blue'))
  // ---- the left half of the sky: two bumpers, the west wall
  t.bumper(90, 174, 0).bumper(142, 176, 1);
  // a hay bale: a ring of rubber with a kick in it, and no lamp
  t.art.bands.push(Array.from({length: 6}, (_, k) => [54 + 12 * Math.cos(k * Math.PI / 3), 300 + 12 * Math.sin(k * Math.PI / 3) / A])); t.disc(54, 300, 16, {id: 'bale', kick: 170});
  for (let k = 0; k < 3; k++) t.standup('west', k, 18, 146 + 22 * k, [1, 0]);
  // ---- the windmill: a spinner in a short lane of its own. The doorman's tip feeds it from above, and the right flipper plays it from below
  t.strip([[104, 334], [108, 360]]).post(104, 330).post(108, 364).strip([[141, 342], [149, 360]]).post(149, 364).post(141, 338); t.spin('wheel', 125, 349); t.insert('wind', 'arrow', 133, 382, 7, 'green', -102);
  // ---- a flipper on the right wall, under the alley, that plays across
  t.art.guides.push([[289, 444], [285, 452]]); t.guide([[289, 442]], [282, 458]).fin([282, 458], 154, 36, 2, 'wall');
  // ---- the field
  t.bank('hail', [19, 338], [19, 396], 'ICE', [1, 0]).insert('ice', 'arrow', 46, 408, 7, 'red', -115);
  t.strip([[15, 487], [27, 494]]);                                          // an eyebrow over the left ditch
  for (let k = 0; k < 4; k++) t.standup('barn', k, 286, 372 + 18 * k, [-1, 0]);
  const X0 = ROAD.RX(0, 0); t.zone('mouth', X0 - 23, 432, X0 + 23, 440); [.11, .27, .48, .68, .88].forEach((v, k) => t.insert('mile' + k, 'round', ROAD.RX(v, 0), ROAD.RY(v), 1.1 + 3 * ROAD.RS(v), k < 4 ? 'white' : 'amber'));
  t.art.road = {spots: ROAD.SPOTS.map(v => ({s: +ROAD.RS(v).toFixed(3), x: [-1, 1].map(r => Math.round(ROAD.RX(v, r))), y: Math.round(ROAD.RY(v) + 5 * ROAD.RS(v))}))};
  const gate = t.zones[t.zones.length - 1], shut = on => { gate.y0 = on ? 432 * A : -99; gate.y1 = on ? 440 * A : -98 }; shut(false);
  for (let k = 0; k < N; k++) t.insert('x' + k, 'round', 104 + 24 * k, 508, 6.8, 'amber').text('X' + (k + 1), 104 + 24 * k, 508, 2); t.text('THE LINE PAYS', 152, 520, 1);
  t.places = [{id: 'line', name: 'THE LINE', x: 200, lamp: 'go', idle: g => g.up ? .2 : 1}, {id: 'anvil', name: 'THE ANVIL', x: 272, lamp: 'anv', idle: () => .2}, {id: 'ice', name: 'THE ICE', x: 24, lamp: 'ice', idle: () => .15}, {id: 'wheel', name: 'THE WINDMILL', x: 105, lamp: 'wind', idle: g => g.wind > 1 ? 1 : .1}];
  // up: how many stand; fell: how many have fallen since it last paid. Slot 4 is at the catch, and the line comes down the lane toward you
  const stand = (g, k, on) => { g.set('line' + k, on); g.lit['line' + k + 0] = on ? 1 : 0 }, fresh = g => { for (let k = 0; k < N; k++) stand(g, k, k === N - 1); g.up = 1; g.fell = 0 };
  const inlane = g => { const b = g.b, dx = b.x - M[0], dy = (b.y / A - M[1]) * A, s = dx * Math.sin(LEAN) - dy * Math.cos(LEAN), d = dx * Math.cos(LEAN) + dy * Math.sin(LEAN); return b.st !== 'free' ? b.st === 'hold' : s > -14 && s < HEAD && Math.abs(d) < W + 6 };
  const miles = (g, n) => { const was = Math.floor(g.miles / 10); g.miles = Math.min(FULL, g.miles + n * g.wind); const k = Math.floor(g.miles / 10); if (k > was) { g.emit2('mile', k); if (k === 5) { g.say('THE ROAD IS OPEN'); g.emit2('grow', 5) } } };
  // a set is finished: one more in the line. Not in front of a catch that is open, and never more than five
  const more = g => { g.count('set'); g.owe = (g.owe || 0) + 1 };
  const owed = g => { if (!g.owe || inlane(g)) return; g.owe--; if (g.up && g.up + g.fell < N) { stand(g, N - 1 - g.up - g.fell, true); g.up++; g.count('stand'); g.emit2('grow', g.up); g.say('THE LINE STANDS ' + (g.up + g.fell)) } else miles(g, 10) };
  t.start = g => { g.miles = 0; g.wind = 1; g.anvils = 0; fresh(g); ROAD.start(g); lane(g) };
  t.tick = (g, edge, keys) => { const b = g.b; timers(g); owed(g); if (b.st === 'serve') plunge(g, keys & 7);
    if (g.wind > 1 && b.st === 'free' && (g.calm -= DT) <= 0) { g.wind--; g.calm = 20 }
    if (b.st === 'road') ROAD.tick(g, edge, g => { g.miles = 0; g.mult = Math.min(3, g.mult + 1); g.say('ALL X' + g.mult); ride(g, 4) });
    // let go of in front of the lane, it is let go beside it
    if (b.st === 'ride') { riding(g, edge, (g, top) => { g.free(116, 232, 60 + 80 * g.rnd(), -260); g.pts(5000 * top); g.emit2('out', top) }); if (b.st === 'free') b.x = b.x > 184 ? Math.max(232, b.x) : Math.max(84, Math.min(146, b.x)) }
    // the catch counts the miles down the road, lamp by lamp, each times what fell
    if (b.st === 'hold' && g.pay) { const q = g.pay; q.t += DT; while (q.n > 0 && q.t > q.at) { q.at += q.gap; q.n--; g.miles--; g.pts(1000 * q.x); if (g.miles % 5 === 0) g.emit2('mile', 1 + g.miles / 10 | 0) } }
    const L = {}; if (b.st !== 'road') for (let k = 0; k < 5; k++) L['mile' + k] = g.miles >= FULL && !g.pay ? (Math.floor(g.t * 7) % 5 === k ? .1 : 1) : g.miles >= 10 * (k + 1) ? 1 : 0;
    for (let k = 0; k < N; k++) L['x' + k] = k < g.fell ? 1 : k < g.up + g.fell ? .3 : 0; show(g, L); shut(g.miles >= FULL && !g.pay && b.st === 'free') };
  t.rule = (g, id, n) => { const b = g.b;
    if (id === 'drain' && !(g.t < g.saved || g.extra)) { g.pts(1000 * g.miles); g.miles = 0; g.wind = 1; g.owe = 0; g.mult = 1; fresh(g) }
    if (id === 'bumper' && g.t - (g.bt || 0) > 1) { g.bt = g.t; miles(g, 1) }
    if (common(g, id, n, lane)) return;
    if (id === 'mouth') { if (ROAD.enter(g)) { g.o.v += .8; g.count('drive'); shut(false); ROAD.dark(g); g.say('DRIVE') } }
    else if (id.startsWith('line')) { const k = +id[4]; if (!g.lit[id + 0]) return; stand(g, k, false); g.up--; g.fell++; g.made('line'); g.pts(3000 * g.fell); miles(g, 2); g.emit2('drop', k); g.count('line'); g.say(g.up ? g.fell + ' DOWN ' + g.up + ' TO GO' : 'THE CATCH IS OPEN X' + g.fell) }
    else if (id === 'catch') { const x = Math.max(1, g.fell), m = g.miles; g.made('line'); g.emit2('grab'); g.count('catch'); g.count('catchx' + x); g.say(m + ' MILES X' + x); g.pay = {t: 0, at: .5, n: m, x, gap: 1.6 / Math.max(10, m)};
      if (x === N) { g.count('squall'); g.pts(50000); g.stormOn(); g.say('SQUALL LINE'); g.emit2('grow', 5) } g.hold(2.4, q => { q.pay = null; q.miles = 0; q.up = q.fell = 0; for (let k = 0; k < N; k++) stand(q, k, false); q.free(...P(CATCH - 6), -60, 250); q.later(1, () => fresh(q)) }) }
    else if (id === 'anvil') { g.made('anvil'); g.count('anvil'); g.pts(5000); miles(g, 5); g.say('UP IN THE ANVIL'); if (++g.anvils % 3 === 0) g.stormOn(); g.emit2('grab'); g.hold(.8, q => { q.emit2('kick'); q.b.hide = true; q.carry([[272, 158], [268, 112]], .3, q => { q.b.hide = false; q.free(264, 108, -230, -60) }) }) }
    else if (id === 'wheel') { const v = Math.min(20, Math.abs(b.vy) / 40 | 0); g.pts(100 * v); g.emit2('spin', v); miles(g, v / 5 | 0); if (b.vy < 0) { g.made('wheel'); g.calm = 20; if (g.wind < 3) { g.wind++; g.say('WIND ' + g.wind) } } }
    else if (id === 'bale') { g.pts(300); g.emit2('sling') }
    else if (id === 'pin') { g.pts(100); g.emit2('knock') }
    else if (id.startsWith('star')) { miles(g, 1); letters(g, 'star', +id[4], 4, g => { g.pts(6000); g.say('CLEAR SKY'); more(g) }) }
    else if (id === 'hail') { const was = g.lit['hail' + n]; drop(g, 'hail', n, 'ICE', 2000, g => { g.say('HAIL'); g.pts(10000); more(g) }); if (was) { g.made('ice'); miles(g, 2) } }
    else if (id === 'west') { if (!g.lit[id + n]) miles(g, 1); letters(g, 'west', n, 3, g => { g.pts(8000); g.say('WEST WIND'); g.rainOn(30); more(g) }) }
    else if (id === 'barn') { if (!g.lit[id + n]) miles(g, 1); letters(g, 'barn', n, 4, g => { g.pts(8000); g.say('BARN DOOR SHUT'); g.saved = Math.max(g.saved, g.t + 12); more(g) }) } };
  return t }
ST.squall = squall; if (typeof module !== 'undefined') module.exports = {squall};
})(typeof window !== 'undefined' ? window : globalThis);
