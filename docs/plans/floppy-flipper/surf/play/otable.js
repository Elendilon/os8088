// EIGHT WAYS: the layout and the rules, for oengine.js. World pixels and lines; 320 x 640.
// ONLY WHAT IS SOLID: ropes, blimp, gondola, hut and boy, pelican, paddles, rocks, sand, the television and its log, shelf,
// clam, boat. Ocho, his arms, the cliff, the clouds and the pier's legs are behind the ball.
(function (root) {
const A = 1.2;
const FINS = [   // what he has to find: the paddle, whose it is, how many blows, what to say
  {id: 'left2', name: 'BLUE FIN', by: 'pelican', need: 2, hint: 'HIT THE PELICAN'}, {id: 'right2', name: 'ORANGE FIN', by: 'boy', need: 2, hint: 'HIT THE BOY'},
  {id: 'left3', name: 'RED FIN', by: 'diver', need: 2, hint: 'HIT THE DIVER'}, {id: 'right3', name: 'DUCK FIN', by: 'boat', need: 1, hint: 'HIT THE WRECK'},
  {id: 'left4', name: 'GREEN FIN', by: 'clam', need: 1, hint: 'INTO THE CLAM'}, {id: 'right4', name: 'A PADDLE', by: 'moray', need: 1, hint: 'HIT THE MORAY'}];

function eightways(B) {
  const t = new B('eightways', 640); t.title = 'EIGHT WAYS'; t.fins = FINS;
  // ---- the sky
  t.line([[8, 306], [8, 4], [312, 4], [312, 306]], {r: 1.5});
  t.hull('blimp', 168, 36, 106, 42);                                        // the blimp: the lid of the table
  t.disc(168, 82, 12, {id: 'gondola', kick: 60});
  t.disc(122, 134, 11, {id: 'gull', n: 0, kick: 150}).disc(202, 118, 11, {id: 'gull', n: 1, kick: 150}).disc(160, 152, 11, {id: 'gull', n: 2, kick: 150});
  t.disc(34, 164, 17, {id: 'pelican', kick: 120, away: 1}).disc(24, 181, 18, {id: 'pelican', kick: 120, away: 1}).line([[8, 196], [44, 198]], {r: 1.5}).line([[44, 198], [62, 205]], {r: 2});                    // the pelican on his post, and the arm's curl in front of it
  t.line([[312, 110], [278, 114], [258, 126]], {r: 1.5}).disc(242, 142, 15, {id: 'boy', kick: 120, away: -1}).line([[248, 157], [262, 180]], {r: 1.5}).line([[262, 180], [312, 180]], {r: 1.5});  // the hut's roof, the boy, the pier's deck
  t.line([[312, 197], [276, 198], [258, 205]], {r: 2});
  // ---- the paddles. left key 1, right key 2
  t.fin('left', 1, [90, 324], 50, 8, 48, 60).fin('right', 2, [230, 324], 50, 172, 48, 60);                       // the two at the surface, both ways
  t.fin('left2', 1, [62, 209], 46, 24, 54, 0, {on: false}).fin('right2', 2, [258, 209], 46, 156, 54, 0, {on: false});
  t.fin('left3', 1, [92, 96], 36, 34, 60, 0, {on: false}).fin('right3', 2, [262, 84], 34, 146, 60, 0, {on: false});
  t.fin('left4', 1, [18, 436], 36, -20, 0, 66, {on: false}).fin('right4', 2, [304, 500], 38, 200, 0, 66, {on: false});     // these two kick down
  // ---- the sea's sides: rocks and urchins, sand and a crab
  t.line([[8, 306], [40, 318], [46, 332], [34, 352], [22, 382], [16, 430], [14, 490], [20, 540]], {r: 2});
  t.line([[312, 306], [280, 316], [270, 330], [278, 346], [296, 362], [306, 392], [308, 470], [304, 530], [312, 552]], {r: 2});
  t.edge = [52, 268];                                                                          // at the surface, past these: the urchins, the crab
  // the television on its floats, and the log under it: the ceiling of the reef
  t.line([[88, 432], [96, 425], [226, 425], [234, 432], [234, 476], [230, 486]], {r: 2, id: 'tv'}).line([[230, 486], [222, 514], [190, 521], [157, 524], [124, 521], [94, 514], [88, 480], [88, 432]], {r: 2, id: 'tv'});
  t.mover('diver', [[104, 384], [140, 374], [186, 378], [222, 388], [186, 396], [140, 394]], 1.5, 14);
  // the reef
  t.line([[20, 540], [24, 547], [33, 549]], {r: 2}).line([[81, 551], [97, 560], [106, 580], [126, 604], [138, 636]], {r: 2}).zone('clam', 34, 548, 80, 566);   // the clam is open: into it
  t.line([[33, 549], [38, 566], [77, 566], [81, 551]], {r: 2});
  t.line([[138, 636], [196, 636]], {r: 2, id: 'eye', mat: 'rubber', kick: 80}).line([[196, 636], [206, 604], [226, 588], [240, 572], [312, 552]], {r: 2, id: 'boat'});
  t.disc(296, 538, 10, {id: 'moray', kick: 90});
  t.displays.push([104, 12], [96, 432]);

  // ---- the rules
  const pts = (g, n) => g.add(n * (g.hang > g.t ? 5 : 1)), AIR = 8;
  t.start = g => { g.got = {}; g.blows = {}; g.hang = 0; g.set3 = 18; g.setn = 0; g.air = AIR; g.rides = 0; g.pearls = 0; g.eye = 0; g.gulls = 0; g.sun = 0; g.suns = 0; g.lap = 0; g.lost = []; g.turn = 0; g.safe = 0; g.side = g.rnd() < .5 ? -1 : 1; t.serve(g) };
  t.serve = (g, saved) => { g.b.st = 'wait'; g.b.x = 74; g.b.y = 170 * A; g.b.vx = g.b.vy = 0; g.pull = 0; g.flat = false; g.air = AIR; g.saved = !!saved; g.lit = g.rnd() * 3 | 0; g.say('HOLD, AND LET GO') };
  t.count = g => Object.keys(g.got).length + 2;
  t.fin1 = (g, by, n = 1) => { const f = FINS.find(q => q.by === by); if (!f || g.got[f.id]) return false; g.blows[by] = (g.blows[by] || 0) + n; if (g.blows[by] < f.need) { g.say(f.need - g.blows[by] + ' MORE'); pts(g, 1000); return true }
    g.got[f.id] = 1; g.T.flips.find(q => q.name === f.id).on = true; pts(g, 25000); g.say(f.name + ': ' + t.count(g) + ' OF 8'); g.safe = Math.max(g.safe, g.t + 8); g.emit('fin', f.id);                                    // ink: a while with nothing to lose
    if (t.count(g) === 8) { if (g.sun) { g.sun = 0; g.gulls = 0; g.emit('sunend') } g.hang = g.t + 40; g.safe = g.hang; g.say('HANG EIGHT!'); g.emit('hang') } return true };
  t.lose = (g, how) => { g.lost.push(how); if (g.t < g.safe) { t.serve(g, true); g.say('SAVED'); g.emit('saved'); return } g.emit('lost', how); g.eye++; if (++g.ballno > 3) { g.over = true; g.b.st = 'over'; g.say('GAME OVER') } else t.serve(g) };
  t.tick = (g, edge, keys) => { const b = g.b; if (g.t - (g.msgt || 0) > 2.4) g.msg = '';
    if (b.st === 'wait') { if (g.hang) g.hang += 1 / 140; if (g.sun) { g.sun += 1 / 140; g.set3 += 1 / 140 } }               // a mode's clock stands while there is no ball
    if (b.st === 'wait') { if (keys & 7) { g.pull = Math.min(1, g.pull + 1 / 140 / 0.9); g.pulled = true } else if (g.pulled) { g.pulled = false; g.up = g.t; g.safe = Math.max(g.saved ? 0 : g.t + 12, g.hang);                                                    // in HANG EIGHT a lost ball comes straight back
      g.first = true; const p = g.pull; g.free(96, 168, 40 + 210 * p, -230 - 150 * p); g.pull = 0; g.emit('launch') } }
    if (g.hang && g.t > g.hang) { g.hang = 0; g.say('WHAT A RIDE'); for (const f of FINS) { g.T.flips.find(q => q.name === f.id).on = false } g.got = {}; g.blows = {}; g.emit('hangend') }
    if (g.sun && g.t > g.sun) { g.sun = 0; g.gulls = 0; g.set3 = g.t + 15; g.setn = 0; g.say('FLAT CALM'); g.emit('sunend') }
    // the sets: small, small, big, then a lull. A SUNDAY SET has no lull: small, big, small, big
    if (g.t > g.set3 && b.st !== 'wait') { if (g.sun && g.setn === 0) g.setn = 1; g.wave(g.setn === 2); g.emit('swell', g.setn); if (g.setn === 2) g.say('THE BIG ONE'); if (g.setn === 2) g.turn = g.t + 3; g.set3 = g.t + (g.sun ? 3.4 : [3.4, 3.4, 18][g.setn]); g.setn = (g.setn + 1) % 3 }
    if (g.turn && g.t > g.turn) { g.turn = 0; g.side = -g.side; if (!g.msg) g.say(g.side > 0 ? 'CURRENT > > >' : 'CURRENT < < <'); g.emit('turn', g.side) }
    // the edges: the urchins, or the crab, take a moment to get hold of it; the current or a wave may take it out again
    const at = b.st === 'free' && g.under === 0.5 ? (b.x < t.edge[0] ? 'urchin' : b.x > t.edge[1] ? 'crab' : '') : ''; if (at) { g.nip = (g.nip || 0) + 1 / 140; if (g.nip > 1.1) { g.nip = 0; return t.lose(g, at) } } else g.nip = 0
    if (b.st === 'free' && !g.flat) { if (g.under === 1) { g.air -= 1 / 140; if (g.air <= 0) { g.flat = true; g.say('FLAT'); g.emit('flat'); const y = b.y / A; g.carry([[b.x, b.y / A], [b.x + (160 - b.x) * .5, Math.max(y, 540)], [160, 616]], 2.4, q => t.lose(q, 'flat'), 'flat') } } else g.air = Math.min(AIR, g.air + 1 / 20) } };
  t.rule = (g, id, n) => { const b = g.b;
    if (id === 'gull') { pts(g, 100); if (g.first) { g.first = false; if (n === g.lit) { pts(g, 5000); g.say('GOOD THROW') } }
      // THE SUNDAY SET: a light on each gull; all three, and the waves come one after another for half a minute
      if (!g.hang && !g.sun && !(g.gulls >> n & 1)) { g.gulls |= 1 << n; pts(g, 500); if (g.gulls === 7 && g.suns && !g.lap) { g.lap = 1; g.gulls = 0; g.say('GULLS AGAIN') } else if (g.gulls === 7) { g.lap = 0; g.sun = g.t + 30; g.safe = Math.max(g.safe, g.t + 12); g.suns++; g.set3 = g.t + 1.6; g.setn = 1; pts(g, 10000); g.say('SUNDAY SET'); g.emit('sun') } } return }
    if (id === 'gondola') { pts(g, 500); return } if (id === 'blimp') { pts(g, 50); return }
    if (id === 'pelican' || id === 'boy' || id === 'diver' || id === 'boat' || id === 'moray') { if (id === 'boat' && g.t - (g.boat || -9) < 1) return; if (id === 'boat') g.boat = g.t; if (!t.fin1(g, id)) pts(g, 500); return }
    if (id === 'clam' && !g.flat) { g.emit('shut'); g.hold(1.3, q => { q.air = AIR; if (!t.fin1(q, 'clam')) { q.pearls++; pts(q, 3000 * q.pearls); q.say('A PEARL') } q.free(57, 540, 30 + 60 * q.rnd(), -60) }); return }
    if (id === 'wave') { const d = n.d; if (!n.big) { b.vy = -210; b.vx += 60 * d; pts(g, 200); return } g.rides++; pts(g, 10000 * g.rides * (g.sun ? 2 : 1)); g.say('RIDING IT'); g.emit('ride'); const x = b.x, e = d > 0 ? 236 : 84;   // the big one: up its shoulder, and off the top of it
      g.carry([[x, 306], [x + 24 * d, 284], [d > 0 ? Math.max(x + 40, e) : Math.min(x - 40, e), 272]], Math.max(0.5, Math.abs(e - x) / 125), q => q.free(e, 270, -70 * d, -430), 'ride'); return }
    if (id === 'eye') { pts(g, 1000); g.say('SOMETHING MOVED'); return } };
  return t;
}
const api = {eightways, FINS};
if (typeof module !== 'undefined') module.exports = api; else root.OT = api;
})(typeof window !== 'undefined' ? window : globalThis);
