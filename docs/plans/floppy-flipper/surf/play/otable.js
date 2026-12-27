// EIGHT WAYS: the layout and the rules, for oengine.js. World pixels and lines; 320 x 640.
// ONLY WHAT IS SOLID: ropes, blimp, gondola, hut and boy, pelican, paddles, rocks, sand, the television and its log, shelf,
// clam, boat. Ocho, his arms, the cliff, the clouds and the pier's legs are behind the ball.
(function (root) {
const A = 1.2;
const FINS = [   // what he has to find: the paddle, whose it is, how many blows, what to say
  {id: 'left2', name: 'BLUE FIN', by: 'pelican', need: 2, hint: 'HIT THE PELICAN'}, {id: 'right2', name: 'ORANGE FIN', by: 'boy', need: 2, hint: 'HIT THE BOY'},
  {id: 'left3', name: 'RED FIN', by: 'diver', need: 2, hint: 'HIT THE DIVER'}, {id: 'right3', name: 'DUCK FIN', by: 'boat', need: 1, hint: 'HIT THE WRECK'},
  {id: 'left4', name: 'GREEN FIN', by: 'clam', need: 1, hint: 'INTO THE CLAM'}, {id: 'right4', name: 'A PADDLE', by: 'moray', need: 1, hint: 'HIT THE MORAY'}];

// WHAT MOVES TAKES TURNS. 640K's bug, 32 x 21, costs the XT 16k to 32k clocks a move, of a VGA frame's 136k (FLIPPER-SPEC 81), and a gull is half as big again: so one
// moves in an image and the next in the next: at 35 images a second each of three steps 11.7 times. turn() is the time thing n last moved
const turn = (t, n, of = 3) => (Math.floor((t * 35 - n) / of) * of + n) / 35;
// THE SKY, three ways to try (`sky`; `round` is the owner's choice). The blimp is a picture: the ball goes in front of her, and only the gondola is solid.
//   perch   the gulls sit where they are out of the way: the lighthouse, the awning, his head. One that is hit takes a turn round the sky and comes back
//   pass    the three of them cross in a V, and then the sky is empty for a while
//   round   they go round the edge of it, a third of the way apart
const PERCH = [[75, 62], [292, 101], [160, 198]], LAP = 6.5;
const SKY = {
  perch: (g, n, q) => { const [hx, hy] = PERCH[n]; if (q.up === undefined || g.t - q.up > LAP) return {x: hx, y: hy, sit: true, on: true};
    const u = (g.t - q.up) / LAP, e = Math.min(1, u * 5, (1 - u) * 5), a = Math.atan2((hy - 140) / 45, (hx - 160) / 105) + (n === 1 ? -1 : 1) * u * 2 * Math.PI, x = 160 + 105 * Math.cos(a), y = 140 + 45 * Math.sin(a); return {x: hx + (x - hx) * e, y: hy + (y - hy) * e, sit: false, on: false} },
  pass: (g, n) => { const T = 15, c = Math.floor(g.t / T), u = g.t % T / 7.5, d = c & 1 ? -1 : 1, x = 160 + d * (-215 + 430 * u) - d * [0, 30, 60][[1, 0, 2][n]], y = 116 + [15, 0, 30][n] * .8 + 4 * Math.sin(g.t * 1.3); return {x, y, sit: false, on: x > 14 && x < 306} },
  round: (g, n) => { const a = turn(g.t, n) * 2 * Math.PI / 15 + n * 2.094; return {x: 160 + 112 * Math.cos(a), y: 138 + 46 * Math.sin(a), sit: false, on: true} }};
const MAIL = [['FISH FOR ALL', g => { g.fed = {pelican: true, boy: true}; g.emit('fed', 'both') }], ['THE BIG ONE', g => { g.wave(true); g.emit('swell', 2) }], ['50,000', (g, pts) => pts(g, 50000)],
  ['GULLS LIT', g => { if (g.hang || g.sun) return; g.gulls = 3; g.lap = 1; g.T.rule(g, 'gull', 2) }], ['IT WAKES', g => { g.whale = 1; g.emit('stir') }]];

function eightways(B, sky = 'round') {
  const t = new B('eightways', 640); t.title = 'EIGHT WAYS'; t.fins = FINS;
  // ---- the sky
  t.line([[8, 306], [8, 4], [312, 4], [312, 306]], {r: 1.5});
  t.disc(168, 82, 12, {id: 'gondola', kick: 60});                            // shut, but in HANG EIGHT
  for (const n of [0, 1, 2]) t.disc(...PERCH[n], 8, {id: 'gull', n, kick: 150});
  t.disc(-50, 100, 9, {id: 'thief', kick: 120}); t.sky = sky;
  t.disc(34, 164, 17, {id: 'pelican', kick: 120, away: 1}).disc(24, 181, 18, {id: 'pelican', kick: 120, away: 1}).line([[8, 196], [44, 198]], {r: 1.5}).line([[44, 198], [62, 205]], {r: 2});                    // the pelican on his post, and the arm's curl in front of it
  t.line([[312, 110], [278, 114], [258, 126]], {r: 1.5}).disc(242, 142, 15, {id: 'boy', kick: 120, away: -1}).line([[248, 157], [262, 180]], {r: 1.5}).line([[262, 180], [312, 180]], {r: 1.5});  // the hut's roof, the boy, the pier's deck
  t.line([[312, 197], [276, 198], [258, 205]], {r: 2});
  // ---- the paddles. left key 1, right key 2
  t.fin('left', 1, [90, 324], 50, 8, 48, 60).fin('right', 2, [230, 324], 50, 172, 48, 60);                       // the two at the surface, both ways
  t.fin('left2', 1, [62, 209], 46, 24, 54, 0, {on: false}).fin('right2', 2, [258, 209], 46, 156, 54, 0, {on: false});
  t.fin('left3', 1, [70, 102], 38, 42, 66, 0, {on: false}).fin('right3', 2, [266, 82], 38, 138, 66, 0, {on: false});         // the two at the top
  t.fin('left4', 1, [17, 494], 50, -28, 0, 50, {on: false}).fin('right4', 2, [305, 494], 50, 208, 0, 50, {on: false});     // the two at the bottom, a pair upside down: the ball floats up to them
  // ---- the sea's sides: rocks and urchins, sand and a crab
  t.line([[8, 306], [40, 318], [46, 332], [34, 352], [22, 382], [16, 430], [14, 490], [20, 540]], {r: 2});
  t.line([[312, 306], [280, 316], [270, 330], [278, 346], [296, 362], [306, 392], [308, 470], [304, 530], [312, 552]], {r: 2});
  t.edge = [60, 260];                                                                          // at the surface, past these: the urchins, the crab
  // the television: the ceiling of the reef. Its loudspeaker is underneath, and throws out what comes to rest there
  t.line([[88, 494], [88, 432], [96, 425], [226, 425], [234, 432], [234, 494]], {r: 2, id: 'tv'});
  t.line([[161, 505], [120, 503], [88, 494]], {r: 2, id: 'boom', kick: 170, away: -1}).line([[161, 505], [202, 503], [234, 494]], {r: 2, id: 'boom', kick: 170, away: 1});
  t.mover('diver', [[108, 386], [140, 372], [184, 370], [218, 380], [186, 398], [142, 400]], 1.5, 11);
  // the reef
  t.line([[20, 540], [24, 547], [33, 549]], {r: 2}).line([[81, 551], [97, 560], [104, 578], [118, 606]], {r: 2}).zone('clam', 34, 548, 80, 566);   // the clam is open: into it
  t.line([[33, 549], [38, 566], [77, 566], [81, 551]], {r: 2});
  t.line([[118, 606], [214, 606]], {r: 2, id: 'eye', mat: 'rubber', kick: 80}).line([[214, 606], [226, 588], [240, 572], [312, 552]], {r: 2, id: 'boat'});     // the eye fills the mouth of the pit
  t.disc(296, 538, 10, {id: 'moray', kick: 90});
  t.displays.push([104, 12], [96, 432]);

  // ---- the rules
  const pts = (g, n) => g.add(n * (g.hang > g.t ? 5 : 1)), AIR = 8, SHALLOW = 352, NIP = 0.5, STAY = 14;
  // THE DISPLAYS' CLIPS (../clips), and how long each holds the ball: its own length. While one is on, the ball is held, every clock of the game stands, and the camera frames
  // the display it is on (0 the blimp's, 1 the television). `ride` is not here: nothing holds a ball that is on a wave
  const CLIP = {gondola: 3, hang: 2, spout: 1.5, sunset: 1.5, gold: 1.25, pearl: 16 / 12, scoop: 1, hook: 1, flat: 29 / 12, gameover: 22 / 12};
  t.play = (g, name, on, then) => { g.clip = g.show = {name, on, t: g.t}; g.hold(CLIP[name], q => { q.show = null; then(q) }) };
  // where the ball just was, and on as it was going
  t.pause = (g, name) => { const b = g.b, v = [b.x, b.y / A, b.vx, b.vy], u = g.under; g.resume = null; t.play(g, name, v[1] < 300 ? 0 : 1, q => { q.free(...(q.resume || v)); q.under = u }) };
  t.start = g => { g.got = {}; g.blows = {}; g.hang = 0; g.set3 = 18; g.setn = 0; g.air = AIR; g.rides = 0; g.pearls = 0; g.eye = 0; g.gulls = 0; g.sun = 0; g.suns = 0; g.lap = 0; g.whale = 0; g.spouts = 0; g.gold = 0; g.jack = 0; g.pot = 50000; g.aboard = false; g.clip = null; g.top = false; g.tossed = {}; g.birds = [{}, {}, {}]; g.dirt = 0; g.drop = null; g.splat = null; g.fed = {}; g.shoal = null; g.nextshoal = 8; g.shoals = g.rnd() * 2 | 0; g.bottle = null; g.bottles = 0; g.thief = null; g.home = null; g.nextthief = 25; g.caught = 0; g.extra = false; g.letters = g.rnd() * 5 | 0; g.lost = []; g.turn = 0; g.safe = 0; g.side = g.rnd() < .5 ? -1 : 1; t.serve(g) };
  t.serve = (g, saved) => { g.b.st = 'wait'; g.b.x = 74; g.b.y = 170 * A; g.b.vx = g.b.vy = 0; g.pull = 0; g.flat = false; g.air = AIR; g.saved = !!saved; g.lit = g.rnd() * 3 | 0; g.say('HOLD, AND LET GO') };
  t.toss = (g, d, at) => { const x = d < 0 ? 82 : 254, y = d < 0 ? 80 : 60; g.carry([at, [at[0] + (x - at[0]) * .3, y - 4], [x - d * 0, y - 14], [x, y]], 0.55, q => q.free(x, y, -14 * d, 0), 'toss') };
  t.count = g => Object.keys(g.got).length + 2;
  t.fin1 = (g, by, n = 1) => { const f = FINS.find(q => q.by === by); if (!f || g.got[f.id]) return false; g.blows[by] = (g.blows[by] || 0) + n; if (g.blows[by] < f.need) { g.say(f.need - g.blows[by] + ' MORE'); pts(g, 1000); return true }
    g.got[f.id] = 1; g.T.flips.find(q => q.name === f.id).on = true; pts(g, 25000); g.say(f.name + ': ' + t.count(g) + ' OF 8'); g.safe = Math.max(g.safe, g.t + 8); g.emit('fin', f.id);                                    // ink: a while with nothing to lose
    if (t.count(g) === 8) { if (g.sun) { g.sun = 0; g.gulls = 0; g.emit('sunend') } g.hang = g.t + 40; g.safe = g.hang; g.say('HANG EIGHT!'); g.emit('hang'); t.pause(g, 'hang') } return true };
  t.lose = (g, how) => { const x = g.b.x;
    // A FRIEND: the pelican fed, or the boy's hook baited, and he has the ball out of there. Once
    if (how === 'urchin' && g.fed.pelican) { g.fed.pelican = false; g.say('GOOD BIRD'); g.emit('scoop', 'pelican'); g.carry([[x, 306], [58, 250], [66, 176], [74, 150]], 0.8, q => t.play(q, 'scoop', 0, q => q.free(98, 158, 90, -250)), 'scoop'); return }
    if (how === 'crab' && g.fed.boy) { g.fed.boy = false; g.say('A BITE'); g.emit('scoop', 'boy'); g.carry([[x, 306], [240, 270], [214, 200], [203, 146]], 1, q => t.play(q, 'hook', 0, q => q.free(200, 144, -90, -190)), 'hook'); return }
    g.lost.push(how); if (g.t < g.safe) { t.serve(g, true); g.say('SAVED'); g.emit('saved'); return } g.emit('lost', how); if (g.extra) { g.extra = false; g.say('EXTRA BALL'); t.serve(g); return } if (++g.ballno > 3) { g.over = true; g.b.st = 'over'; g.clip = {name: 'gameover', on: x > 0 && g.b.y / A > 300 ? 1 : 0, t: g.t}; g.say('GAME OVER') } else t.serve(g) };
  t.tick = (g, edge, keys) => { const b = g.b; if (g.t - (g.msgt || 0) > 2.4) g.msg = '';
    if (g.show) { const d = 1 / 140; for (const k of ['safe', 'set3', 'nextthief', 'nextshoal']) g[k] += d; for (const k of ['hang', 'sun', 'turn', 'thief']) if (g[k]) g[k] += d; if (g.shoal) g.shoal.t += d; if (g.splat) g.splat.t += d }
    if (b.st === 'wait') { if (g.hang) g.hang += 1 / 140; if (g.sun) { g.sun += 1 / 140; g.set3 += 1 / 140 } }               // a mode's clock stands while there is no ball
    if (b.st === 'wait') { if (keys & 7) { g.pull = Math.min(1, g.pull + 1 / 140 / 0.9); g.pulled = true } else if (g.pulled) { g.pulled = false; g.up = g.t; g.safe = Math.max(g.saved ? 0 : g.t + 12, g.hang);                                                    // in HANG EIGHT a lost ball comes straight back
      g.first = true; const p = g.pull; g.free(96, 168, 30 + 120 * p, -190 - 30 * p); g.pull = 0; g.emit('launch') } }
    if (g.hang && g.t > g.hang) { g.hang = 0; g.say('WHAT A RIDE'); for (const f of FINS) { g.T.flips.find(q => q.name === f.id).on = false } g.got = {}; g.blows = {}; g.emit('hangend') }
    if (g.sun && g.t > g.sun) { g.sun = 0; g.gulls = 0; g.set3 = g.t + 15; g.setn = 0; g.say('FLAT CALM'); g.emit('sunend') }
    // the sets: small, small, big, then a lull. A SUNDAY SET has no lull: small, big, small, big
    if (g.t > g.set3 && b.st !== 'wait') { if (g.sun && g.setn === 0) g.setn = 1; g.wave(g.setn === 2); g.emit('swell', g.setn); if (g.setn === 2) g.say('THE BIG ONE'); if (g.setn === 2) { g.turn = g.t + 3 } g.set3 = g.t + (g.sun ? 3.4 : [3.4, 3.4, 18][g.setn]); g.setn = (g.setn + 1) % 3 }
    if (g.turn && g.t > g.turn) { g.turn = 0; g.side = -g.side; if (!g.bottle && g.bottles++ % 2 === 0) g.bottle = {x: g.side > 0 ? 65 : 255};                    // where the current comes from, after every second big wave
      if (!g.msg) g.say(g.side > 0 ? 'CURRENT > > >' : 'CURRENT < < <'); g.emit('turn', g.side) }
    // ---- the gulls, wherever this sky has them
    g.birds.forEach((q, n) => { Object.assign(q, SKY[sky](g, n, q)); const c = t.circles.find(c => c.id === 'gull' && c.n === n); c.x = q.x; c.y = q.y * A; c.on = q.on });
    // what one of them lets go, over his head: it falls, it lands, he is not amused, and it runs down and is gone; a wave, or his head under water, has it off at once
    if (g.dirt) { const n = g.dirt - 1, q = g.birds[n]; if (Math.abs(q.x - 158) < 26 && q.y < 204) { g.drop = {x: q.x, y: q.y + 8, v: 20}; g.dirt = 0; g.emit('drop') } }
    if (g.drop) { g.drop.v += 300 / 140; g.drop.y += g.drop.v / 140; if (g.drop.y > 219) { g.splat = {x: g.drop.x, t: g.t}; g.drop = null; g.say('SPLAT'); g.emit('splat') } }
    if (g.splat && g.t - g.splat.t > 14) g.splat = null;
    if (g.splat && g.t - g.splat.t > 2.5 && (b.st === 'free' && g.under === 1 && b.y / A > 380 || g.waves.some(w => w.big && w.t > 2.65))) { g.splat = null; g.say('THAT IS BETTER'); pts(g, 2500); g.emit('clean') }
    // STOP THIEF: one of the three goes for an ice cream, puts its mask on, and is off with it over the cliff; worth less the longer it takes, and the third one back is an extra ball, once a game.
    // It is a gull of the three, so there is never a fourth to draw; then it finds its place in the round again
    const th = t.circles.find(c => c.id === 'thief'); th.on = false;
    if (g.thief) { const q = g.birds[g.thiefn], T = turn(g.t, g.thiefn), u = (T - g.thief) / 9, c = t.circles.find(c => c.id === 'gull' && c.n === g.thiefn); c.on = false;
      if (u < 0) { const f = 1 + (T - g.thief) / 1.2; q.x = g.from[0] + (284 - g.from[0]) * f; q.y = g.from[1] + (128 - g.from[1]) * f } else { q.x = 284 - 330 * u; q.y = 128 - 40 * Math.sin(u * 3.2) + 9 * Math.sin(T * 2.2); th.on = true } q.sit = false; q.on = false; th.x = q.x; th.y = q.y * A;
      if (u > 1) { g.home = {n: g.thiefn, t: g.t, x: -40, y: 110}; g.thief = null; g.nextthief = g.t + 35; g.emit('away') } }
    else if (g.t > g.nextthief && b.st === 'free' && !g.hang && !g.sun && !g.home) { let n = 0; g.birds.forEach((q, i) => { if (Math.hypot(q.x - 284, q.y - 128) < Math.hypot(g.birds[n].x - 284, g.birds[n].y - 128)) n = i }); g.thiefn = n; g.from = [g.birds[n].x, g.birds[n].y]; g.thief = g.t + 1.2; g.say('STOP THIEF'); g.emit('steal') }
    if (g.home) { const h = g.home, q = g.birds[h.n], u = (turn(g.t, h.n) - h.t) / 2, c = t.circles.find(c => c.id === 'gull' && c.n === h.n); if (u >= 1) g.home = null; else { const f = Math.max(0, u); q.x = h.x + (q.x - h.x) * f; q.y = h.y + (q.y - h.y) * f; q.sit = false; c.on = false } }
    // THE SHOAL: it comes out of the rocks into the lane beside the set, one side or the other, where the diver never is, stays a while and goes in again. The ball through it and
    // somebody eats: the pelican first, then the hook. Fed, he has the ball out on his side, once
    if (g.shoal) { const s = g.shoal, u = turn(g.t, 1, 2) - s.t, f = Math.max(0, Math.min(1, u / 2, (STAY - u) / 2)); s.x = 160 + s.d * (180 - 70 * f * (2 - f)); s.y = 436 + 13 * Math.sin(u * .9); s.in = u > STAY / 2 ? s.d : -s.d;
      if (b.st === 'free' && !g.flat && g.under === 1 && f > .5 && Math.hypot((b.x - s.x) / 30, (b.y / A - s.y) / 19) < 1) { const w = !g.fed.pelican ? 'pelican' : !g.fed.boy ? 'boy' : ''; g.shoal = null; g.nextshoal = g.t + 26; pts(g, 2000); if (w) { g.fed[w] = true; g.say(w === 'boy' ? 'HOOK BAITED' : 'PELICAN FED') } else { pts(g, 8000); g.say('FULL UP') } g.emit('fed', w) } else if (u > STAY) { g.shoal = null; g.nextshoal = g.t + 7 } }
    else if (g.t > g.nextshoal) { g.shoal = {x: -60, y: 436, d: g.shoals++ & 1 ? -1 : 1, t: g.t, in: 0} }
    // A MESSAGE IN A BOTTLE: it comes in behind the third wave and goes the way the current goes. The ball opens it
    if (g.bottle) { const s = g.bottle; s.x += g.side * 17 / 140; if (b.st === 'free' && !g.flat && Math.abs(b.x - s.x) < 15 && Math.abs(b.y / A - 304) < 15) { g.bottle = null; const [say, f] = MAIL[g.letters++ % 5]; pts(g, 3000); g.emit('letter'); f(g, pts); g.say(say) } else if (s.x < 56 || s.x > 264) g.bottle = null }
    // the edges: the urchins, or the crab, take a moment to get hold of it; the current or a wave may take it out again
    const at = b.st === 'free' && g.under === 0.5 ? (b.x < t.edge[0] ? 'urchin' : b.x > t.edge[1] ? 'crab' : '') : ''; if (at) { g.nip = (g.nip || 0) + 1 / 140; if (g.nip > (t.nip ?? NIP)) { g.nip = 0; return t.lose(g, at) } } else g.nip = 0
    if (b.st === 'free' && !g.flat) { if (g.under === 1 && b.y / A > SHALLOW) { g.air -= 1 / 140; if (g.air <= 0) { g.flat = true; g.say('FLAT'); g.emit('flat'); const y = b.y / A; g.carry([[b.x, b.y / A], [b.x + (160 - b.x) * .5, Math.max(y, 540)], [160, 616]], CLIP.flat, q => { q.clip = null; t.lose(q, 'flat') }, 'flat'); g.clip = {name: 'flat', on: 1, t: g.t} } } else g.air = Math.min(AIR, g.air + 1 / 20) } };
  t.rule = (g, id, n) => { const b = g.b;
    if (id === 'gull') { const q = g.birds[n]; if (sky === 'perch') q.up = g.t; if (b.y / A < q.y - 3 && !g.dirt && !g.drop && !g.splat && g.t > (g.nextdirt || 0) && g.rnd() < .3) { g.dirt = n + 1; g.nextdirt = g.t + 80 } }
    if (id === 'thief') { if (!g.thief) return; pts(g, 1000 * Math.min(20, Math.round(20 - 15 * (g.t - g.thief) / 9))); g.home = {n: g.thiefn, t: g.t, x: g.birds[g.thiefn].x, y: g.birds[g.thiefn].y}; g.thief = null; g.nextthief = g.t + 35; g.caught++; if (g.caught < 3) g.say(3 - g.caught + ' TO GO'); else if (g.caught === 3) { g.extra = true; g.say('EXTRA BALL') } else g.say('GOT IT BACK'); g.emit('caught'); return }
    if (id === 'gull') { pts(g, 100); if (g.first) { g.first = false; if (n === g.lit) { pts(g, 5000); g.say('GOOD THROW') } }
      // THE SUNDAY SET: a light on each gull; all three, and the waves come one after another for half a minute
      if (!g.hang && !g.sun && !(g.gulls >> n & 1)) { g.gulls |= 1 << n; pts(g, 500); if (g.gulls === 7 && g.suns && !g.lap) { g.lap = 1; g.gulls = 0; g.say('GULLS AGAIN') } else if (g.gulls === 7) { g.lap = 0; g.sun = g.t + 30; g.safe = Math.max(g.safe, g.t + 12); g.suns++; g.set3 = g.t + 1.6; g.setn = 1; pts(g, 10000); g.say('SUNDAY SET'); g.emit('sun'); if (b.st === 'free' && !g.flat) t.pause(g, 'sunset') } } return }
    if (id === 'flip') { g.top = n === 'left3' || n === 'right3'; return }
    // THE BLIMP: what the two at the top are for. The gondola is shut. Off a top fin it is a knock, and a knock puts 25,000 more behind the door. In HANG EIGHT the door is
    // open, and whatever comes to it goes in: the display shows what goes on in there, the clock stands, and it comes out with all that is behind the door
    if (id === 'gondola') { if (g.hang && b.st === 'free' && !g.flat) { const n = g.pot; g.pot = 50000; g.jack++; g.aboard = true; g.emit('aboard'); 
        g.b.x = 168; g.b.y = 82 * A; t.play(g, 'gondola', 0, q => { q.aboard = false; pts(q, n); q.say('BLIMP JACKPOT'); q.emit('jackpot'); q.free(176, 100, q.rnd() < .5 ? -70 : 70, 60) }); return }
      if (g.top) { g.top = false; g.pot += 25000; pts(g, 5000); g.say('KNOCK KNOCK'); g.emit('knock') } else pts(g, 500); return }
    if (id === 'boom') { b.vy = 60; return }
    // the pelican and the boy, when they have no fin left to lose, put the ball UPSTAIRS, on the fin at the top
    if ((id === 'pelican' && g.got.left2 && g.got.left3 || id === 'boy' && g.got.right2 && g.got.right3) && b.st === 'free' && !g.flat && !(g.t < (g.tossed[id] || 0))) { g.tossed[id] = g.t + 15; pts(g, 1000); g.say('UPSTAIRS'); g.emit('toss', id); t.toss(g, id === 'pelican' ? -1 : 1, [b.x, b.y / A]); return }
    if (id === 'pelican' || id === 'boy' || id === 'diver' || id === 'boat' || id === 'moray') { if (id === 'boat' && g.t - (g.boat || -9) < 1) return; if (id === 'boat') g.boat = g.t; if (t.fin1(g, id)) return; pts(g, 500);
      // the hole in the wreck: with the duck gone there is room for a ball in it, and there is gold behind the duck
      if (id === 'boat' && b.x > 236 && b.st === 'free' && !g.flat) { g.carry([[b.x, b.y / A], [264, 588]], 0.22, q => t.play(q, 'gold', 1, q => { q.gold++; pts(q, 3000 * q.gold); q.say('GOLD'); q.emit('gold'); q.free(258, 556, -150, -120) }), 'hole') }
      return }
    if (id === 'clam' && !g.flat) { g.emit('shut'); b.x = 57; b.y = 552 * A; const out = q => { q.air = AIR; const v = [57, 540, 30 + 60 * q.rnd(), -60]; if (!t.fin1(q, 'clam')) { q.pearls++; pts(q, 3000 * q.pearls); q.say('A PEARL') } if (q.show) q.resume = v; else q.free(...v) };
      if (g.got.left4) t.play(g, 'pearl', 1, out); else g.hold(1.3, out); return }                                                    // (the fin comes out of it the first time, and that is no pearl)
    if (id === 'wave') { const d = n.d; if (!n.big) { b.vy = -210; b.vx += 60 * d; pts(g, 200); return } g.rides++; pts(g, 10000 * g.rides * (g.sun ? 2 : 1)); g.say('RIDING IT'); g.emit('ride'); const x = b.x, e = d > 0 ? 236 : 84;   // the big one: up its shoulder, and off the top of it
      g.carry([[x, 306], [x + 24 * d, 284], [d > 0 ? Math.max(x + 40, e) : Math.min(x - 40, e), 272]], Math.max(0.6, Math.abs(e - x) / 125), q => q.free(e, 270, -70 * d, -430), 'ride'); return }
    // WHAT LIVES DOWN THERE: two knocks and he is awake, and blows; and the ball goes up with it, to the top
    if (id === 'eye' && !g.flat) { g.whale++; g.air = AIR; if (g.whale < 2) { pts(g, 5000); g.say('SOMETHING MOVED'); g.emit('stir'); return }
      g.whale = 0; g.spouts++; pts(g, 25000 * g.spouts); g.say('THAR SHE BLOWS'); g.emit('spout'); const d = g.got.left3 && (!g.got.right3 || g.spouts & 1) ? -1 : 1, x = 161 + d * 88;
      t.play(g, 'spout', 1, g => g.carry([[b.x, 618], [161, 570], [x - d * 14, 530], [x, 490], [x, 300], [x + d * 6, 90], d < 0 ? [80, 78] : [256, 60]], 1.5, q => q.free(d < 0 ? 80 : 256, d < 0 ? 78 : 60, -14 * d, 0), 'spout')); return }  };
  return t;
}
const api = {eightways, FINS, SKY: Object.keys(SKY), PERCH};
if (typeof module !== 'undefined') module.exports = api; else root.OT = api;
})(typeof window !== 'undefined' ? window : globalThis);
