// AIM=1: a player who knows where on a main fin each thing is kicked from (within 4 px), and goes for the next fin.
// node ocheck.js [minutes a player] [share of balls it misses, or all four] : plays EIGHT WAYS by script and says what happens. Nothing here is about fun.
const F = require('./oengine.js'), {eightways, FINS} = require('./otable.js');
const AT = {pelican: [1, 18], boy: [2, 29], diver: [-1, 50], clam: [-1, 20], boat: [-2, 20], moray: [-2, 28]};   // which fin (- is downward), and how far along it
const aims = g => { const b = new F.Auto(g, 1); return function (f, above, u) { const n = FINS.filter(q => !g.got[q.id]).map(q => AT[q.by]).find(([k]) => Math.abs(k) === f.key && (k > 0) === above && (f.name === 'left' || f.name === 'right')); return n ? n[1] + (b.rnd() - .5) * 8 : u } };
// ...and dunks when what it wants next is below: from the middle at the diver, from a side down that lane
const dunks = g => { const b = new F.Auto(g, 2); let x = 0; return g => { if (g.b.st !== 'free' || g.wet() <= 0 || g.wet() >= 1) { x = 0; return false } const by = FINS.filter(q => !g.got[q.id]).map(q => q.by); const w = {diver: 160, clam: 100, boat: 234, moray: 218}[by.find(q => q !== 'pelican' && q !== 'boy')]; if (!w || (by.includes('pelican') && by.includes('boy'))) return false; if (!x) x = w + (b.rnd() - .5) * 16; return Math.abs(g.b.x - x) < 3 } };
const MIN = +(process.argv[2] || 60), med = a => { a = [...a].sort((x, y) => x - y); return a.length ? a[a.length >> 1] : 0 }, pc = (a, b) => Math.round(100 * a / (b || 1));
for (const miss of process.argv[3] ? [+process.argv[3]] : [0, 0.15, 0.3, 0.5]) {
  let steps = 0, games = 0, balls = [], lost = {}, ev = {}, sky = 0, surf = 0, sea = 0, quiet = 0, wait = 0, stuck = 0, out = 0, finT = {}, scores = [], hangs = 0, nfin = [], seed = 1, glen = [];
  while (steps < MIN * 60 * 140) { const g = new F.Game(eightways, seed), a = new F.Auto(g, seed++, miss); if (process.env.AIM) { a.aim = aims(g); a.dunk = dunks(g) } let born = 0, last = 0, lastFlip = 0, px = 0, py = 0, still = 0, was = 'wait';
    while (!g.over && g.t < 1800) { g.step(a.keys()); steps++; const b = g.b;
      if (b.st === 'free') { if (was === 'wait') { born = last = lastFlip = g.t } const w = g.wet(); w >= 1 ? sea++ : w > 0 ? surf++ : sky++; if (g.t - last > 1.5) quiet++; if (g.t - lastFlip > 3) wait++;
        if (Math.hypot(b.x - px, b.y - py) > 3) { px = b.x; py = b.y; still = g.t } else if (g.t - still > 6) { stuck++; console.log('  STUCK at', b.x.toFixed(0), (b.y / 1.2).toFixed(0), 'seed', seed - 1, 't', g.t.toFixed(1)); g.over = true }
        if (b.x < 0 || b.x > 320 || b.y < 0 || b.y > 660 * 1.2) { out++; console.log('  OUT', b.x, b.y / 1.2); g.over = true } } else last = lastFlip = g.t;
      was = b.st;
      for (const [id, n] of g.ev) { ev[id] = (ev[id] || 0) + 1; if (['dive', 'splash', 'surface'].includes(id)) continue; last = g.t; if (id === 'flip') lastFlip = g.t;
        if (id === 'fin') (finT[n] = finT[n] || []).push(g.t); if (id === 'hang') hangs++; if (id === 'lost') { lost[n] = (lost[n] || 0) + 1; balls.push(g.t - born) } if (id === 'saved') { lost.saved = (lost.saved || 0) + 1 } } }
    games++; scores.push(g.score); nfin.push(g.T.flips.filter(f => f.on).length); glen.push(g.t) }
  const m = steps / 140 / 60, r = id => ((ev[id] || 0) / m).toFixed(1);
  console.log(`misses ${pc(miss, 1)}%: ${games} games, median ${(med(glen) / 60).toFixed(1)} min; a ball ${med(balls).toFixed(0)} s; score ${med(scores)}; paddles at the end ${med(nfin)}; HANG EIGHT ${(hangs / games).toFixed(2)} a game; stuck ${stuck} out ${out}`);
  console.log(`   lost: ${Object.entries(lost).map(([k, v]) => k + ' ' + v).join(', ')} | time in sky ${pc(sky, sky + surf + sea)}% surface ${pc(surf, sky + surf + sea)}% sea ${pc(sea, sky + surf + sea)}% | nothing touched over 1.5 s ${pc(quiet, sky + surf + sea)}%, no fin over 3 s ${pc(wait, sky + surf + sea)}%`);
  console.log(`   a minute: flips ${r('flip')} gull ${r('gull')} gondola ${r('gondola')} pelican ${r('pelican')} boy ${r('boy')} diver ${r('diver')} clam ${r('clam')} boat ${r('boat')} moray ${r('moray')} rides ${r('ride')} dives ${r('dive')} flat ${r('flat')} eye ${r('eye')} dunk ${r('dunk')}`);
  console.log('   first won, median s (share of games): ' + FINS.map(f => `${f.id} ${med(finT[f.id] || []).toFixed(0)} (${pc((finT[f.id] || []).length, games)}%)`).join('  '));
}
