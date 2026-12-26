// node export.js : layout.json, what the ball meets, for the painter (world pixels and lines) and overlay.py
const {Game, A} = require('./oengine.js'), {eightways} = require('./otable.js'), g = new Game(eightways, 1), T = g.T, r = v => Math.round(v * 10) / 10;
require('fs').writeFileSync(__dirname + '/layout.json', JSON.stringify({sea: 308, edge: T.edge,
  walls: T.walls.map(w => ({a: [r(w.ax), r(w.ay / A)], b: [r(w.bx), r(w.by / A)], r: w.r, id: w.id || ''})), circles: T.circles.map(c => ({x: c.x, y: r(c.y / A), r: c.r, id: c.id, n: c.n})),
  hulls: (T.hulls || []).map(c => ({x: c.x, y: r(c.y / A), rx: c.rx, ry: r(c.ry / A), id: c.id})), zones: T.zones.map(z => ({id: z.id, box: [z.x0, r(z.y0 / A), z.x1, r(z.y1 / A)]})),
  movers: T.movers.map(m => ({id: m.id, r: m.r, step: m.step, pts: m.pts.map(p => [p[0], r(p[1] / A)])})), displays: T.displays,
  fins: T.flips.map(f => ({key: f.name, side: f.key === 1 ? 'left' : 'right', piv: [f.px, r(f.py / A)], len: f.len, rest: r(f.rest * 180 / Math.PI), up: r(f.up * 180 / Math.PI), down: r(f.down * 180 / Math.PI)}))}, null, 1));
