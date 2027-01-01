// HAILSTONE by hand: every goal once, with a ball put where a flipper sends one. A line for each; it exits 1 if one does not happen. (It does nothing when it is only required: ../export.js takes every .js here.)
if (require.main === module) {
const S = require('../sengine.js'), {hail} = require('./hail.js'); let bad = 0; const ok = (n, v, x = '') => { console.log(v ? 'ok  ' : 'FAIL', n, x); if (!v) bad = 1 };
const fresh = (heat, size = 0, seed = 3) => { const g = new S.Game(hail, seed); g.free(152, 500, 0, 0); g.heat = heat; g.size = size; g.ups = 0; return g };
const run = (g, sec, keys = () => 0, stop = () => false) => { const e = new Set(); for (let i = 0; i < S.HZ * sec && !stop(g, e); i++) { g.step(keys(i, g)); for (const [k] of g.ev) e.add(k); for (const [k] of g.fx) e.add(k); if (g.b.z) e.add('deck') } return e };
// off a flipper, as ../sfan.js does it: the ball lies u along it, and the key goes down. null: that depth does not do it
const shot = (name, u, heat, size, sec, z = 0, roll = 0, seed = 7) => { const g = fresh(heat, size, seed), f = g.T.flips.find(q => q.name === name), a = f.rest, ca = Math.cos(a), sa = Math.sin(a), n = f.dir < 0 ? [sa, -ca] : [-sa, ca], h = 8.2 + f.r0 + (f.r1 - f.r0) * u / f.len; g.free(f.px + ca * u + n[0] * h, (f.py + sa * u + n[1] * h) / S.A, ca * roll, sa * roll, z); const e = run(g, sec, i => i < 30 ? f.key : 0); return {g, e} };
const find = (name, heat, size, sec, want, z = 0) => { let n = 0, one = null; for (const roll of [0, 50, 120]) for (let u = 10; u < 46; u += .5) { const r = shot(name, u, heat, size, sec, z, roll); if (want(r)) { n++; one ??= r } } return {px: +(n / 6).toFixed(1), ...one} };
let r;
{ const g = fresh(3), h = fresh(0); g.free(152, 330, 0, -60); h.free(152, 330, 0, -60); ok('a warm ball under the storm goes up, and a cold one comes down', run(g, 1.5).has('deck') && !run(h, 1.5).has('deck')) }
{ const g = new S.Game(hail, 5); const e = run(g, 9, i => i < 120 ? 1 : 0, (g, e) => e.has('deck')); ok('the ball is served warm, and is on the anvil by itself', e.has('deck'), g.t.toFixed(1) + ' s') }
r = find('left', 0, 0, 2, r => r.e.has('deck')); ok('left flipper, cold: over a star, and up', r.px >= 3, r.px + ' px');
r = find('left', 0, 0, 4, r => r.e.has('gulf') && r.e.has('deck')); ok('left flipper, cold: the gulf wind warms it and throws it up', r.px >= 3, r.px + ' px');
r = find('topL', 2, 1, 1.2, r => r.e.has('sun'), 1); ok('upstairs, left: over the top, into the sun, and it is warm again', r.px >= 1.5 && r.g.stats.sun, r.px + ' px');
r = find('topR', 2, 0, 1.2, r => r.e.has('anvil'), 1); ok('upstairs, right: HAIL', r.px >= 3, r.px + ' px');
r = find('topL', 3, 0, 1.2, r => r.e.has('bumper'), 1); ok('upstairs, left: a blue bumper', r.px >= 3, r.px + ' px');
{ const g = fresh(3, 0), trip = n => { g.heat = 3; g.cool = 0; g.free(152, 300, 0, -100); run(g, 4, () => 0, g => g.b.z); for (let k = 0; k < n; k++) { const h = g.heat; g.free(188, 138, 0, -200, 1); run(g, .3, () => 0, g => g.heat < h) } if (n < 3) { g.free(152, 160, 0, 0); g.cool = 2.99; while (g.heat) { g.cool = 2.99; run(g, .02) } } };
  trip(3); ok('up, and three blue bumpers: PEA', g.size === 1 && g.heat === 0); trip(1); ok('one is not ice enough the second time', g.size === 1); trip(2); ok('two are: PENNY', g.size === 2); trip(3); ok('and three: GOLF BALL', g.size === 3) }
r = find('sideR', 0, 1, 2.5, r => r.e.has('vault') && r.g.size === 2); ok('side flipper, cold: the vault, and a coat', r.px >= 3, r.px + ' px');
r = find('sideR', 0, 0, 1.5, r => r.e.has('cold')); ok('side flipper: the cold front', r.px >= 3, r.px + ' px');
r = find('right', 0, 0, 1.5, r => r.e.has('house') && [0, 1, 2, 3, 4].some(k => !r.g.lit['win' + k])); ok('right flipper, cold: a window goes', r.px >= 3, r.px + ' px');
r = find('right', 3, 0, 1.5, r => r.e.has('ice0')); ok('right flipper, warm: the first knockdown', r.px >= 3, r.px + ' px'); ok('and only the one', !r.g.lit.ice00 && r.g.lit.ice10);
r = find('right', 0, 0, 1.5, r => r.e.has('ice0')); ok('right flipper, cold: two at a blow', !r.g.lit.ice00 && !r.g.lit.ice10, r.px + ' px');
{ const g = fresh(3, 2), f = g.T.flips.find(q => q.name === 'right'), ca = Math.cos(f.rest), sa = Math.sin(f.rest); let n = 0; while (n++ < 8 && !g.stats.catch) { const u = 31, h = 8.2 + f.r0 + (f.r1 - f.r0) * u / f.len; run(g, .4); g.heat = 3; g.free(f.px + ca * u - sa * h, (f.py + sa * u + ca * h) / S.A, 0, 0); run(g, 1.8, i => i < 30 ? 2 : 0) }
  ok('warm, a shot at a time: all down, and the catch', g.stats.catch === 1 && g.stats.kept === 1 && g.size === 0, n - 1 + ' shots'); run(g, 3); ok('and they come up again', g.lit.ice00 === 1 && g.lit.ice20 === 1) }
r = find('right', 0, 5, 1.6, r => r.g.stats.record === 1); ok('a SOFTBALL, cold: through all three, and into the freezer', r.px >= 1.5, r.px + ' px');
{ const g = fresh(0); for (let k = 0; k < 5; k++) { g.free(115, 430, 0, -500); run(g, .8) } ok('five windows: the insurance, and lightning', g.stats.insurance === 1 && g.wx.storm === 1) }
{ const g = fresh(0); for (const x of [114, 130, 146, 162]) { g.free(x, 120, 0, -260, 1); run(g, .35) } ok('H A I L: the anvil spreads, and lightning', g.wx.storm === 1) }
{ const g = fresh(0); for (const [x, y] of [[168, 352], [204, 364], [238, 350], [206, 442], [250, 452]]) { g.heat = 0; g.free(x, y, 0, 0); run(g, .05); g.free(152, 480, 0, 0); run(g, .05) } ok('five stars: rain', g.wx.rain > 0) }
{ const g = fresh(0); for (const y of [150, 170, 190]) { g.free(104, y, -200, 0); run(g, .1) } ok('the cold front: the next coat is two', g.twice === true); g.free(252, 222, 0, -200); run(g, .5); ok('and it is', g.size === 2) }
{ const g = fresh(0); for (const [x, y, v] of [[270, 440, 200], [270, 457, 200], [270, 474, 200], [36, 455, -200], [36, 472, -200], [36, 489, -200]]) { g.free(x, y, v, 0); run(g, .12) } ok('six at the walls: a heat wave', g.wave > 20); g.free(152, 130, 0, 0, 1); run(g, 4); ok('and it does not cool by itself', g.heat > 0) }
{ const g = fresh(0, 4); g.saved = 0; g.extra = 0; g.free(152, 625, 0, 200); run(g, .5); ok('a ball lost is a stone lost', g.size === 0 && g.ballno === 2) }
process.exit(bad) }
