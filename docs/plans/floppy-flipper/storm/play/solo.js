// each table's own idea, exercised: does it happen, how often, and what comes of it (three minutes of script a seed)
const {Game, Hand, HZ, A} = require('./sengine.js'), T = require('./stables.js'); const c = {};
for (const id in T) { const o = c[id] = {}; const add = (k, n = 1) => o[k] = (o[k] || 0) + n; let mins = 0;
  for (let s = 1; s <= 10; s++) { const g = new Game(T[id], s), a = new Hand(g, s); let was = '', ex = 0; for (let i = 0; i < HZ * 180 && !g.over; i++) { g.step(a.keys()); mins += 1 / HZ / 60; const b = g.b;
      if (b.st !== was) { if (was === 'ride') add('let go or thrown at line ' + Math.round(b.y / A / 40) * 40); if (was === 'road') add('road: mile ' + (g.o.z > 4.7 ? 'all the way' : g.o.m)); if (was === 'cloud') add(b.y / A < 200 ? 'came out above' : 'came out below'); was = b.st }
      for (const [e] of g.fx) if (['made', 'thunder', 'ditch', 'gone', 'storm', 'rain'].includes(e)) add(e); if (!isFinite(b.x + b.y)) { add('NAN'); break } } }
  console.log(id, mins.toFixed(0) + ' min', JSON.stringify(o)) }
