// THE PAGE'S FLOAT MODEL, PLAYED BY THE PAGE'S SCRIPT, and counted as ochecks.py counts the integer one.
//   node opage.js '{"miss":0.15,"aim":1,"games":12,"seed":1,"cap":900}'     one line of JSON
// The player, its aims and its dunks are ../play/ocheck.js's own lines; nothing of the page is touched.
const F = require('../play/oengine.js'), {eightways, FINS} = require('../play/otable.js');
const J = JSON.parse(process.argv[2] || '{}'), cap = J.cap || 900;
const AT = {pelican: [1, 18], boy: [2, 29], diver: [-1, 50], clam: [-1, 20], boat: [-2, 20], moray: [-2, 28]};
const aims = g => { const b = new F.Auto(g, 1); return function (f, above, u) { if (f.name === 'left4' || f.name === 'right4') return 38 + (b.rnd() - .5) * 12; const n = FINS.filter(q => !g.got[q.id]).map(q => AT[q.by]).find(([k]) => Math.abs(k) === f.key && (k > 0) === above && (f.name === 'left' || f.name === 'right')); return n ? n[1] + (b.rnd() - .5) * 8 : u } };
const dunks = g => { const b = new F.Auto(g, 2); let x = 0; return g => { if (g.b.st !== 'free' || g.wet() <= 0 || g.wet() >= 1) { x = 0; return false } const by = FINS.filter(q => !g.got[q.id]).map(q => q.by); const w = {diver: 160, clam: 100, boat: 234, moray: 218}[by.find(q => q !== 'pelican' && q !== 'boy')]; if (!w || (by.includes('pelican') && by.includes('boy'))) return false; if (!x) x = w + (b.rnd() - .5) * 16; return Math.abs(g.b.x - x) < 3 } };
const NAMES = ['left', 'right', 'left2', 'right2', 'left3', 'right3', 'left4', 'right4'], HOW = {urchin: 0, crab: 1, flat: 2};
const out = [];
for (let n = 0; n < (J.games || 10); n++) {
  const seed = (J.seed || 1) + n, g = new F.Game(B => eightways(B), seed), a = new F.Auto(g, seed, J.miss || 0); a.nopush = !!J.nopush;
  if (J.aim) { a.aim = aims(g); a.dunk = dunks(g) }
  const G = {ev: {}, flips: Array(8).fill(0), have: Array(8).fill(0), balls: [], lost: [0, 0, 0], saved: [0, 0, 0], where: [0, 0, 0], quiet: 0, nofin: 0, tv: [], loops: {}, stuck: 0, out: 0, low: 8, first: Array(6).fill(-1)};
  let born = 0, last = 0, lastFlip = 0, px = 0, py = 0, still = 0, was = 'wait', box = null, rep = {}, tv = 0, played = 0; const hit = [];
  while (!g.over && g.t < cap) {
    g.step(a.keys()); const b = g.b; g.T.flips.forEach((f, i) => { if (f.on) G.have[i]++ });
    if (b.st === 'free') { if (was === 'wait') { born = last = lastFlip = g.t } const w = g.wet(), X = b.x, Y = b.y / 1.2; played++; G.where[w >= 1 ? 2 : w > 0 ? 1 : 0]++; if (g.t - last > 1.5) G.quiet++; if (g.t - lastFlip > 3) G.nofin++; G.low = Math.min(G.low, g.air);
      if (X > 86 && X < 236 && Y > 494 && Y < 526) tv += 1 / 140; else if (tv) { G.tv.push(tv); tv = 0 }
      if (Math.hypot(b.x - px, b.y - py) > 3) { px = b.x; py = b.y; still = g.t } else if (g.t - still > 6) { G.stuck++; break }
      if (!box || lastFlip > box.t || X < box.x0 && box.x1 - X > 45 || X > box.x1 && X - box.x0 > 45 || Y < box.y0 && box.y1 - Y > 45 || Y > box.y1 && Y - box.y0 > 45) box = {x0: X, x1: X, y0: Y, y1: Y, t: g.t};
      else { box.x0 = Math.min(box.x0, X); box.x1 = Math.max(box.x1, X); box.y0 = Math.min(box.y0, Y); box.y1 = Math.max(box.y1, Y); if (g.t - box.t > 5) { const k = `(${Math.round((box.x0 + box.x1) / 20) * 10},${Math.round((box.y0 + box.y1) / 20) * 10})`; G.loops[k] = (G.loops[k] || 0) + 1; box = null } }
      if (b.x < 0 || b.x > 320 || b.y < 0 || b.y > 660 * 1.2) { G.out++; break }
    } else { last = lastFlip = g.t; box = null; if (tv) { G.tv.push(tv); tv = 0 } }
    was = b.st;
    for (const [id, m] of g.ev) {
      if (id === 'flip' || b.st !== 'free') rep = {}; else if (['pelican', 'boy', 'gull', 'moray', 'gondola', 'boat', 'diver', 'thief'].includes(id)) { const k = id + (m ?? ''); rep[k] = (rep[k] || 0) + 1; if (rep[k] === 4) { const q = `4 in a row: ${k}`; G.loops[q] = (G.loops[q] || 0) + 1 } }
      G.ev[id] = (G.ev[id] || 0) + 1; if (['dive', 'splash', 'surface'].includes(id)) continue; last = g.t; if (id === 'flip') { lastFlip = g.t; const k = NAMES.indexOf(m); if (g.t - (hit[k] ?? -1) > .1) G.flips[k]++; hit[k] = g.t }
      if (id === 'fin') { const k = FINS.findIndex(q => q.id === m); if (G.first[k] < 0) G.first[k] = g.t }
      if (id === 'lost') { G.lost[HOW[m]]++; G.balls.push(g.t - born) } if (id === 'saved') G.saved[HOW[g.lost[g.lost.length - 1]]]++ }
  }
  G.score = g.score; G.t = g.t; G.played = played / 140; G.fins = g.T.flips.filter(f => f.on).length; G.over = g.over; G.have = G.have.map(v => v / 140); out.push(G);
}
console.log(JSON.stringify(out));
