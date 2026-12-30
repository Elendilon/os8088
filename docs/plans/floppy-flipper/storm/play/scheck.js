// node scheck.js [table|all] [games]: plays each layout by script and says what happens on it. Not whether it is fun. Games stop at four minutes.
const {Game, Hand, HZ} = require('./sengine.js'), T = {...require('./stables.js'), ...require('./county.js')}, {fork} = require('child_process');
const names = process.argv[2] && process.argv[2] !== 'all' ? [process.argv[2]] : Object.keys(T), games = +process.argv[3] || 24;
function run(name, from, to) { const c = {}, band = [], gaps = [], quiet = [], balls = [], stuck = [], loops = {}; let out = 0, play = 0, score = [];
  for (let s = from; s <= to; s++) { const g = new Game(T[name], s), a = new Hand(g, s); let last = null, lq = null, bt = 0, sx = 0, sy = 0, st = 0, box = null;
    for (let i = 0; i < HZ * 240 && !g.over; i++) { g.step(a.keys()); const b = g.b, l = b.y / 1.2; let ev = 0;
      for (const [id, n] of g.ev) { const k = id === 'flip' ? 'flip ' + n : id; if (id !== 'lost') c['ev ' + k] = (c['ev ' + k] || 0) + 1; ev++; if (id === 'lost') { balls.push(bt / HZ); bt = 0; last = null } if (id === 'flip') { box = null; if (last !== null && i - last > 14) gaps.push((i - last) / HZ); last = i } }
      if (ev || b.st !== 'free') { if (lq !== null && b.st === 'free') quiet.push((i - lq) / HZ); lq = i }
      if (b.st !== 'serve' && b.st !== 'over') { bt++; play++; const k = Math.max(0, l / 100 | 0); band[k] = (band[k] || 0) + 1 } if (b.st !== 'free') { last = last === null ? null : i; box = null; st = i }
      if (b.st === 'free') { if (!box) box = {x0: b.x, x1: b.x, y0: l, y1: l, i}; box.x0 = Math.min(box.x0, b.x); box.x1 = Math.max(box.x1, b.x); box.y0 = Math.min(box.y0, l); box.y1 = Math.max(box.y1, l); if (box.x1 - box.x0 > 50 || box.y1 - box.y0 > 50) box = null; else if (i - box.i > 5 * HZ) { const k = [Math.round((box.x0 + box.x1) / 20) * 10, Math.round((box.y0 + box.y1) / 20) * 10]; loops[k] = (loops[k] || 0) + 1; box = null }
        if (Math.hypot(b.x - sx, b.y - sy) > 5) { sx = b.x; sy = b.y; st = i } else if (i - st > HZ * 4) { stuck.push([b.x | 0, l | 0]); st = i; b.vx += 200 * (g.rnd() - .5); b.vy -= 200 }
        if (b.x < 0 || b.x > 320 || b.y < -20) { out++; g.free(150, 300, 0, 0) } } }
    score.push(g.score); for (const k in g.stats) c[k] = (c[k] || 0) + g.stats[k] }
  return {c, band, gaps, quiet, balls, stuck, out, play, score, loops} }
if (process.argv[2] === '--shard') process.on('message', m => process.send(run(...m), () => process.exit()));
else for (const name of names) { const got = []; const N = 4; let left = N; for (let k = 0; k < N; k++) { const p = fork(__filename, ['--shard']); p.send([name, k * games / N + 1 | 0, (k + 1) * games / N | 0]); p.on('message', m => { got.push(m); if (!--left) report(name, got) }) } }
function report(name, got) { const all = k => got.flatMap(g => g[k]).sort((x, y) => x - y), balls = all('balls'), gaps = all('gaps'), stuck = got.flatMap(g => g.stuck), c = {}, band = [], loops = {}, quiet = all('quiet'), hush = quiet.filter(x => x > 1.5).reduce((x, y) => x + y, 0), sc = all('score');
  const play = got.reduce((x, g) => x + g.play, 0), out = got.reduce((x, g) => x + g.out, 0), long = gaps.filter(x => x > 3).reduce((x, y) => x + y, 0);
  for (const g of got) { for (const k in g.c) c[k] = (c[k] || 0) + g.c[k]; for (const k in g.loops) loops[k] = (loops[k] || 0) + g.loops[k]; g.band.forEach((v, i) => band[i] = (band[i] || 0) + (v || 0)) }
  const q = (a, f) => (a[a.length * f | 0] || 0), min = play / HZ / 60, where = {}; stuck.forEach(s => where[s] = (where[s] || 0) + 1); const line = f => Object.entries(c).filter(([k]) => f(k)).sort((x, y) => y[1] - x[1]).map(([k, v]) => k.replace('ev ', '') + ' ' + (v / min).toFixed(1)).join(', ');
  console.log(`\n${name}: ${balls.length} balls in ${min.toFixed(0)} min; a ball lasts ${q(balls, .5).toFixed(0)} s (10th ${q(balls, .1).toFixed(0)}, 90th ${q(balls, .9).toFixed(0)}); score ${q(sc, .5)}`
    + `\n  between flips: median ${q(gaps, .5).toFixed(2)} s, 90th ${q(gaps, .9).toFixed(2)}; waits over 3 s ${(100 * long / (play / HZ)).toFixed(0)}%; nothing touched for over 1.5 s ${(100 * hush / (play / HZ)).toFixed(0)}%`
    + `\n  time by 100 lines %: ${band.map(x => (100 * x / play).toFixed(0)).join(' ')} | stuck ${stuck.length} ${JSON.stringify(where).slice(0, 160)} | loops ${JSON.stringify(loops).slice(0, 160)} | escaped ${out}`
    + '\n  a MINUTE: ' + line(k => !k.startsWith('ev ')) + '\n  touched: ' + line(k => k.startsWith('ev '))) }
