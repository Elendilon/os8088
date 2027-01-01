// What a SUPERCELL table can take ready made: the road into the picture, and the lane of knockdowns with a catch above it.
(function (root) {
const SF = typeof module !== 'undefined' ? require('./sengine.js') : root.SF, {A, HZ} = SF, DT = 1 / HZ;
// ---- the road of ../photo/field.py, to the pixel. roadx: what the field was rendered with (1.5: county, road; 0: the first field)
//   K = road(1.5); K.build(t) in the layout (the zone 'mouth', the lamps mile0..4 in a line down the middle of it); K.start(g); K.enter(g) when 'mouth' is hit going up; K.tick(g, edge, far) while b.st is 'road'
//   far(g): the ball is at the storm, and is yours. What lies on it: g.things
function road(roadx = 1.5) { const SPOTS = [.2, .4, .6, .8], RY = t => 436 - 60 * Math.pow(t, .82), RS = t => (RY(t) - 366) / 70;
  const RX = (t, rut) => { const d = (RY(t) - 372) * A, y = 285 * 3.6 / d; return 152 + d * (roadx + .9 * Math.sin(y * .035) * Math.min(1, y / 30) + .95 * rut) / 3.6 };
  const stock = g => { const s = [0, 1, 2, 3].sort(() => g.rnd() - .5), r = () => g.rnd() < .5 ? -1 : 1; g.things = [{k: 'van', s: s[0], rut: r()}, {k: 'cow', s: s[1], rut: r()}, {k: 'can', s: s[2], rut: r()}] }, dark = g => { for (let k = 0; k < 5; k++) g.lit['mile' + k] = 0 };
  return {SPOTS, RX, RY, RS, stock, dark,
    build(t) { const x = RX(0, 0); t.zone('mouth', x - 23, 432, x + 23, 440); [.06, .27, .48, .68, .88].forEach((v, k) => t.insert('mile' + k, 'round', RX(v, 0), RY(v), 1.1 + 3 * RS(v), k < 4 ? 'white' : 'amber'));
      t.art.road = {spots: SPOTS.map(v => ({s: +RS(v).toFixed(3), x: [-1, 1].map(r => Math.round(RX(v, r))), y: Math.round(RY(v) + 5 * RS(v))}))} },
    start(g) { g.vans = 0; stock(g) },
    enter(g) { const b = g.b; if (b.vy > -150) return false; const s = b.x > RX(0, 0) ? 1 : -1; g.made('road'); g.count('road'); g.o = {z: .02, v: -b.vy / 100, m: 0, rut: s, r: s}; b.st = 'road'; g.emit2('road'); return true },
    tick(g, edge, far) { const b = g.b, o = g.o, d = DT * .60; if (edge & 1) o.rut = -1; if (edge & 2) o.rut = 1; o.r += Math.sign(o.rut - o.r) * Math.min(Math.abs(o.rut - o.r), DT * 9);
      const z0 = o.z; o.v -= (o.v > 0 ? 4.6 : 3) * d; o.z += o.v * d; const u = Math.max(0, Math.min(1, o.z / 4.7)); b.y = RY(u) * A; b.x = RX(u, o.r); b.r = Math.max(2, 1 + 7 * RS(u));
      const m = Math.min(5, Math.floor(u * 5 + .5)); if (m > o.m) { o.m = m; g.pts(1000 * m); g.emit2('mile', m); g.lit['mile' + (m - 1)] = 1 }
      if (o.v > 0) for (const q of g.things) { const z = SPOTS[q.s] * 4.7; if (z0 < z && o.z >= z && Math.abs(o.r - q.rut) < 1) { q.gone = true; g.count(q.k); g.emit2(q.k);
        if (q.k === 'cow') { o.v = -2.2; g.pts(2500); g.say('MOO'); q.gone = false; q.hit = g.t } else if (q.k === 'can') { o.v += 2.4; g.pts(3000); g.say('FULL TANK') } else { g.vans++; g.pts(5000 * g.vans); g.say('CHASERS ' + (g.vans % 3 || 3) + ' OF 3'); if (g.vans % 3 === 0) { g.stormOn(); g.pts(30000) } } } }
      g.things = g.things.filter(q => !q.gone);
      if (u >= 1) { g.say('INTO THE STORM'); g.count('far'); g.pts(25000); stock(g); dark(g); b.r = 8; far(g) }
      else if (o.z <= 0 && o.v < 0) { b.r = 8; if (g.msg === '') g.say('MILE ' + o.m); g.free(RX(0, o.r), 446, 40 * o.r, 150); if (g.things.length < 2) stock(g); dark(g) } }} }
// ---- three (or more) down in line, and the catch above them. x: its middle; y: the line of the lowest; word: a letter a target. It is open at the foot; its head is closed unless o.open
//   K = lineup(x, y, 'EYE'); K.build(t); in rule(): if (K.rule(g, id, caught)) return; caught(g) pays; the ball is let go down the lane by itself, or by you if it returns true
function lineup(x, y, word, o = {}) { const n = word.length, step = o.step || 24, top = y - step * n - 12, w = 22, nm = o.id || 'line', names = [...word].map((_, k) => nm + k);
  return {top, build(t) { const a = top - 8; t.strip([[x - w, a], [x - w, y + 16]]).post(x - w, y + 20).strip([[x + w, a], [x + w, y + 16]]).post(x + w, y + 20); if (!o.open) t.strip([[x - w, a], [x - w + 10, a - 13], [x + w - 10, a - 13], [x + w, a]]);
      names.forEach((id, k) => t.bank(id, [x - 17, y - step * k], [x + 17, y - step * k], word[k], [0, 1])); t.hole(nm + 'catch', x, top + 8).insert(nm + 'go', 'arrow', x, y + 40, 8, 'amber', -90) },
    rule(g, id, caught) { const k = names.indexOf(id); if (k >= 0) { if (g.lit[id + 0]) { g.lit[id + 0] = 0; g.set(id, false); g.pts(3000 * (k + 1)); g.emit2('drop', k); g.count('line'); g.say(k === n - 1 ? 'THE CATCH IS OPEN' : ['ONE DOWN', 'TWO DOWN', 'THREE DOWN', 'FOUR DOWN'][k]) } return true }
      if (id !== nm + 'catch') return false; g.emit2('grab'); g.count('catch'); const up = q => { names.forEach(i => q.set(i, false)); q.later(.9, () => names.forEach(i => { q.set(i, true); q.lit[i + 0] = 1 })) };
      if (caught(g)) { up(g); return true } const z = g.b.z || 0; g.hold(1.1, q => { up(q); q.free(x, top + 12, 0, 260, z) }); return true }} }
const api = {road, lineup}; if (typeof module !== 'undefined') module.exports = api; else root.KIT = api;
})(typeof window !== 'undefined' ? window : globalThis);
