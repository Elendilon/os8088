// node sfan.js [table]: from a ball rolling out along each flipper, struck at every half pixel: what it meets first that matters. px: how wide the window is
const {Game, HZ, A} = require('./sengine.js'), T = {...require('./stables.js'), ...require('./county.js')};
const dull = /^(flip|sling|inL|inR|outL|outR|drain|band|warm\d|wheat\d|crop\d|star.|mill)$/;
for (const name of process.argv[2] ? [process.argv[2]] : Object.keys(T)) { console.log('\n' + name);
  for (const wind of name === 'wind' ? [-150, 0, 150] : [0]) for (const f0 of T[name](require('./sengine.js').Builder).flips) { const got = []; for (const roll of [0, 50, 120])
    for (let u = 10; u <= f0.len + 5; u += .5) { const g = new Game(T[name], 7); if (g.T.wind) g.T.wind = (g, x, y) => y > 150 && y < 470 ? wind : 0; const f = g.T.flips.find(q => q.name === f0.name), a = f.rest, ca = Math.cos(a), sa = Math.sin(a), n = f.dir < 0 ? [sa, -ca] : [-sa, ca], h = 8.2 + f.r0 + (f.r1 - f.r0) * u / f.len;
      g.free(f.px + ca * u + n[0] * h, (f.py + sa * u + n[1] * h) / A, ca * roll, sa * roll); let hit = 'nothing', top = 640;
      for (let i = 0; i < HZ * 2.6; i++) { g.step(i < 30 ? f.key : 0); top = Math.min(top, g.b.y / A); const e = g.ev.find(([id]) => !dull.test(id)); if (e) { hit = e[0] + (e[1] !== undefined && !/bumper/.test(e[0]) ? e[1] : ''); break } if (g.b.st !== 'free') { hit = g.b.st; break } if (i > 60 && g.ev.some(([id]) => /flip/.test(id))) break }
      got.push(hit === 'nothing' ? 'nothing(' + Math.round(top / 50) * 50 + ')' : hit) }
    const c = {}; got.forEach(x => c[x] = (c[x] || 0) + 1); console.log(`  ${f0.name}${name === 'wind' ? ' wind ' + wind : ''}: ` + Object.entries(c).filter(([k, n]) => n > 4).sort((a, b) => b[1] - a[1]).map(([k, n]) => k + ' ' + (n / 6).toFixed(1)).join(', ')) } }
