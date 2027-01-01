// SUPERCELL's PLAY MODEL: ../../retro/play/engine.js plus what these layouts need, and one source for what is SOLID and what is DRAWN.
//   T.art     every rail, post, target and insert, for the renderer (../photo/) as well as for the ball
//   states    'ride', 'road', 'cloud', 'serve': the ball is somebody else's; a table's tick() moves it. b.r is its size, b.hide that it is behind something
//   wind      T.wind(g, x, line) -> a push across, in true units a second a second
//   weather   lightning is FLASH TO BANG: a flash lights a place, and there are so many seconds until the thunder; rain floods the ditches: an outlane gives the ball back
//   levels    on(1) ... on(0): what is built between is on a raised deck (b.z 1). A ball meets its own level's things and no others; off a deck's edge it drops to the floor.
//             deck(poly) is clear plastic: the picture shows through it, and so does a ball on the floor
//   rails     rail(id, [[x, line, h], ...]): a ramp and the wires after it, as ONE track. h is its height in pixels (a deck is at 26). It climbs on the ball's own speed and rolls back if that is not enough
// Like its parent it proves a layout, not the 8088. World pixels and LINES in, true units inside.
(function (root) {
const FF = typeof module !== 'undefined' ? require('../../retro/play/engine.js') : root.FF;
const {A, HZ, R} = FF, DT = 1 / HZ, D = Math.PI / 180;
const arc = (cx, cy, r, a0, a1, n = 14) => Array.from({length: n + 1}, (_, k) => { const a = (a0 + (a1 - a0) * k / n) * D; return [cx + r * Math.cos(a), cy + r * Math.sin(a) / A] });
const SH = {arrow: [[1.35, 0], [0, .95], [0, .42], [-1.15, .42], [-1.15, -.42], [0, -.42], [0, -.95]], bolt: [[.35, -1.3], [-.62, .15], [-.05, .15], [-.35, 1.3], [.66, -.25], [.08, -.25]],
  drop: [[0, -1.35], ...Array.from({length: 20}, (_, k) => { const a = (-28 + k * 12.4) * D; return [.78 * Math.cos(a), .28 + .78 * Math.sin(a)] })], chev: [[0, -.9], [1, .1], [1, .75], [0, -.2], [-1, .75], [-1, .1]],
  round: Array.from({length: 36}, (_, k) => [Math.cos(k * 10 * D), Math.sin(k * 10 * D)]), star: Array.from({length: 10}, (_, k) => { const a = (k * 36 - 90) * D, q = k % 2 ? .48 : 1.12; return [q * Math.cos(a), q * Math.sin(a)] })};
const COL = {amber: [1, .55, .08], red: [1, .1, .06], blue: [.1, .45, 1], green: [.12, .9, .25], white: [1, .95, .8], violet: [.55, .2, 1]};

class Builder extends FF.Builder {
  constructor(n, h) { super(n, h); this.art = {outer: [], lane: null, guides: [], dividers: [], posts: [], bumpers: [], slings: [], banks: [], standups: [], holes: [], spinners: [], displays: [], apron: [], cards: [], gi: [], inserts: [], text: [], flippers: [], bands: []}; this.lamps = {}; this.wind = null; this.places = [] }
  outer(p) { this.art.outer.push(p); return this.line(p, {r: 1.7}) }
  strip(p, o) { this.art.guides.push(p); return this.line(p, {r: 1.7, ...o}) }
  divider(x, y0, y1) { this.art.dividers.push([[x, y0], [x, y1]]); return this.line([[x, y0], [x, y1]], {r: 3}) }
  post(x, y) { this.art.posts.push([x, y]); return this.disc(x, y, 4.2, {mat: 'rubber'}) }
  bumper(x, y, n, col) { this.art.bumpers.push([x, y, 'b' + n, n % 3, COL[['red', 'blue', 'amber'][n % 3]]]); return this.disc(x, y, 16, {kick: 215, id: 'bumper', n}) }
  band(pts) { this.art.bands.push(pts); for (const p of pts) { this.art.posts.push(p); this.disc(p[0], p[1], 3.6, {mat: 'rubber'}) } return this.line(pts, {closed: true, r: 5, mat: 'rubber', id: 'band'}) }
  // drop targets from a to b; `dir`: the way they face
  bank(id, a, b, word, dir) { const n = word.length, k0 = this.art.banks.length; this.art.banks.push({id, a, b, word, dir}); for (let k = 0; k < n; k++) { const p = f => [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; this.line([p((k + .08) / n), p((k + .92) / n)], {r: 3, id, n: k, soft: true}); this.lamps[id + k] = 1 } return this }
  standup(id, n, x, y, dir) { this.art.standups.push([id + n, x, y, dir]); this.lamps[id + n] = 0; return this.line([[x, y - 8], [x, y + 8]], {r: 2.2, id, n}) }
  hole(id, x, y) { this.art.holes.push([x, y]); return this.zone(id, x - 7, y - 6, x + 7, y + 6) }
  spin(id, x, y) { this.art.spinners.push([x, y]); return this.zone(id, x - 13, y - 5, x + 13, y + 5) }
  insert(name, shape, x, y, r, col, deg = 0) { const a = deg * D; this.lamps[name] = 0; this.art.inserts.push([name, SH[shape].map(([u, v]) => [x + r * (u * Math.cos(a) - v * Math.sin(a)), y + r * (u * Math.sin(a) + v * Math.cos(a)) / A]), COL[col]]); return this }
  text(s, x, y, big = 0) { this.art.text.push([s, x, y, big]); return this }
  display(x, y) { this.art.displays.push([x, y]); return this }
  fin(piv, deg, len, key, name) { const q = [piv[0] + len * Math.cos(deg * D), piv[1] + len * Math.sin(deg * D) / A]; this.art.flippers.push({key: name, piv, len, rest: deg, up: deg > 90 ? deg + 57 : deg - 57}); return this.flip(piv, q, key, name) }
  // the arch over the top, and the shooter's lane at the right if there is one
  shell(x0, x1, lane) { const r = 70, y = 64, X = lane ? 307 : x1; this.outer([[x0, 614], [x0, y], ...arc(x0 + r, y, r, 180, 270).slice(1), ...arc(X - r, y, r, 270, 360), [X, lane ? 640 : 614]]);
    if (lane) { this.art.lane = [[x1, 640], [x1, 128]]; this.line(this.art.lane, {r: 1.7}); this.line([[x1, 128], [X, 116]], {r: 1, oneway: [0, -1]}) } return this }
  // the classic foot: lanes, slings, the main pair, the apron
  foot(x0, x1) { const c = (x0 + x1) / 2, m = x => 2 * c - x, L = x0 + 28, P = [c - 49, 590], S = [[L + 29, 508], [L + 29, 540], [c - 54, 557]];
    for (const f of [x => x, m]) { const left = f === m ? 0 : 1; this.art.guides.push([[f(L), 516], [f(L), 560], [f(L + 4), 567], [f(c - 60), 588]]); this.guide([[f(L), 516], [f(L), 560], [f(L + 4), 567]], [f(P[0]), P[1]]); this.post(f(L), 512);
      const s = S.map(([x, y]) => [f(x), y]); this.art.slings.push(s); for (const q of s) this.disc(q[0], q[1], 3.7, {mat: 'rubber'}); this.line([s[0], s[1], s[2]], {r: 4.6, mat: 'rubber'}); this.line([s[0], s[2]], {r: 5, mat: 'rubber', kick: 230, min: 60, id: 'sling', n: left ? 0 : 1});
      this.zone(left ? 'outL' : 'outR', Math.min(f(x0 + 2), f(L - 2)), 566, Math.max(f(x0 + 2), f(L - 2)), 578).zone(left ? 'inL' : 'inR', Math.min(f(L + 3), f(L + 25)), 528, Math.max(f(L + 3), f(L + 25)), 536);
      this.fin([f(P[0]), P[1]], left ? 26 : 154, 39, left ? 1 : 2, left ? 'left' : 'right'); const ap = [[f(x0 + 2), 606], [f(c - 28), 633], [f(c - 28), 660], [f(x0 + 2), 660]]; this.art.apron.push(ap); this.line([[f(x0), 606], [f(c - 27), 634], [f(c - 27), 645]], {r: 1});
      this.art.cards.push(left ? [x0 + 13, 624, x0 + 77, 639.5] : [m(x0 + 77), 624, m(x0 + 13), 639.5]); this.art.gi.push([f(L + 9), 540]);
      this.insert(left ? 'outL' : 'outR', 'round', f(x0 + 14), 540, 6, 'red').insert(left ? 'inL' : 'inR', 'round', f(L + 14.5), 526, 5.6, 'green') }
    this.insert('rain', 'drop', c - 28, 536, 11, 'blue').insert('bolt', 'bolt', c + 28, 536, 11, 'amber').insert('again', 'round', c, 597, 6.5, 'red'); this.text('RAIN', c - 28, 552).text('LIGHTNING', c + 27, 552); this.c = c; return this }
}

class Game extends FF.Game {
  constructor(make, seed = 1) { super(() => make(Builder), seed) }
  reset() { this.lit = {}; this.wx = {rain: 0, storm: 0}; this.strike = null; this.next = 0; this.gap = 8; this.mult = 1; this.stats = {}; this.fx = []; super.reset(); for (const k in this.T.lamps) this.lit[k] = this.lit[k] ?? this.T.lamps[k] }
  pts(n) { this.add(n * this.mult) }
  count(k) { this.stats[k] = (this.stats[k] || 0) + 1 }
  // the weather
  rainOn(sec = 25) { if (!this.wx.rain) { this.emit2('rain'); this.say('RAIN: THE DITCHES FLOOD') } this.wx.rain = Math.max(this.wx.rain, sec) }
  stormOn() { if (!this.wx.storm) { this.wx.storm = 1; this.gap = 8; this.next = this.t + 1.5; this.emit2('storm'); this.say('LIGHTNING') } }
  emit2(id, n) { this.fx.push([id, n]); this.count(id) }
  weather(dt) { const w = this.wx, b = this.b; if (w.rain > 0) { w.rain -= dt; if (w.rain <= 0) { w.rain = 0; this.emit2('dry') } }
    if (!w.storm) return; const s = this.strike;
    if (!s) { if (this.t > this.next && b.st === 'free') { const P = this.T.places, q = P[Math.floor(this.rnd() * P.length)]; this.strike = {q, t: this.gap, of: this.gap}; this.emit2('flash', q.x); this.say(q.name + ': ' + this.gap) } return }
    if (b.st === 'free') s.t -= dt;                                       // the count waits while the ball is somebody else's
    if (s.t <= 0) { this.emit2('thunder', s.q.x); this.strike = null; this.next = this.t + 2.2; this.gap--; if (this.gap < 2) { w.storm = 0; this.say('THE STORM GOES BY'); this.emit2('gone') } } }
  made(place) { const s = this.strike; if (!s || s.q.id !== place) return; const left = Math.ceil(s.t); this.pts(5000 * left * (9 - s.of)); this.say('BEFORE THE THUNDER: ' + left); this.emit2('made', s.q.x); this.strike = null; this.next = this.t + 2.4; this.gap = Math.max(2, this.gap - 1) }
  // an outlane, in the rain, gives it back
  ditch(side) { const x0 = side ? this.T.art.outer[0][this.T.art.outer[0].length - 1][0] : 15, x = side ? (this.T.art.lane ? 275 : 291) : 29; if (!this.wx.rain) return false; this.say('THE DITCH HAS IT'); this.emit2('ditch'); this.pts(2000);
    this.carry([[x, 572], [x, 440], [x + (side ? -8 : 8), 424]], 1.1, g => g.free(x + (side ? -10 : 10), 420, side ? -90 : 90, -60), 'ditch'); return true }
  step(keys) { this.fx.length = 0; const T = this.T, b = this.b; if (T.wind && b.st === 'free') b.vx += T.wind(this, b.x, b.y / A) / HZ; super.step(keys); if (!this.over) this.weather(1 / HZ) }
}
// the script that plays: FF.Auto, and what to do while the ball is somebody else's
class Hand extends FF.Auto { keys() { const b = this.g.b; if (b.st === 'serve') { if (!this.p) this.p = 20 + this.rnd() * 150 | 0; if (--this.p > 1) return 1; this.p = 0; return 0 } if (b.st === 'ride') return this.rnd() < .004 ? 1 + (this.rnd() * 2 | 0) : 0; if (b.st !== 'free') return 0; return super.keys() } }
// ---- levels and rails
const DECK = 26, STEEP = 7.2 * 306;                                        // a slope up costs what gravity takes, not the table's own lean
const blank = () => ({guides: [], dividers: [], posts: [], bumpers: [], slings: [], banks: [], standups: [], holes: [], spinners: [], gi: [], inserts: [], text: [], flippers: [], bands: []});
Object.assign(Builder.prototype, {
  on(z) { this.floorart ??= this.art; this.upart ??= blank(); this.lv = z; this.art = z ? this.upart : this.floorart; return this },
  line(p, o = {}) { return FF.Builder.prototype.line.call(this, p, {z: this.lv || 0, ...o}) },
  disc(x, y, r, o = {}) { return FF.Builder.prototype.disc.call(this, x, y, r, {z: this.lv || 0, ...o}) },
  zone(id, a, b, c, d, o = {}) { return FF.Builder.prototype.zone.call(this, id, a, b, c, d, {z: this.lv || 0, ...o}) },
  flip(...a) { FF.Builder.prototype.flip.apply(this, a); this.flips[this.flips.length - 1].z = this.lv || 0; return this },
  deck(pts) { (this.decks ??= []).push(pts.map(q => [q[0], q[1] * A])); ((this.floorart ?? this.art).decks ??= []).push(pts); return this },
  // o.wire: the point its wires begin at (before it, a solid ramp). o.to: the level it ends on. o.from: the level it begins on. o.min: the speed it takes to get in. The way in is the first stretch's
  rail(id, pts, o = {}) { const p = pts.map(q => [q[0], q[1] * A, q[2] || 0]), L = [0]; for (let i = 1; i < p.length; i++) L.push(L[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]));
    const d = Math.hypot(p[1][0] - p[0][0], p[1][1] - p[0][1]); (this.rails ??= []).push({id, p, L, dir: [(p[1][0] - p[0][0]) / d, (p[1][1] - p[0][1]) / d], from: 0, to: 0, min: 60, w: 11, on: true, ...o});
    ((this.floorart ?? this.art).rails ??= []).push({id, pts, wire: o.wire ?? 0}); return this }});
const within = (P, x, y) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if (P[i][1] > y !== P[j][1] > y && x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c };
const outer0 = Builder.prototype.outer; Builder.prototype.outer = function (p) { const z = this.lv; this.lv = 2; outer0.call(this, p); this.lv = z; return this };                                // the cabinet stands on both levels
const G0 = {sub: Game.prototype.sub, free: FF.Game.prototype.free};
Object.assign(Game.prototype, {
  free(x, l, vx, vy, z = 0) { G0.free.call(this, x, l, vx, vy); this.b.z = z; this.b.h = z ? DECK : 0 },
  set(id, on) { const T = this.T; for (const w of T.all?.walls ?? T.walls) if (w.id === id) w.on = on; for (const c of T.all?.circles ?? T.circles) if (c.id === id) c.on = on; for (const r of T.rails ?? []) if (r.id === id) r.on = on },
  enter(r, v) { const b = this.b; b.st = 'rail'; this.on = {r, s: 0, v, top: false, hm: Math.max(...r.p.map(q => q[2]))}; this.emit2('rail'); this.emit(r.id + ':in') },
  sub(keys) { const T = this.T, b = this.b;
    if (!T.decks && !T.rails) return G0.sub.call(this, keys);
    if (b.st === 'rail') { const o = this.on, {r} = o, D_ = DT / 3, n = r.p.length; let i = 1; while (i < n - 1 && r.L[i] < o.s) i++; const a = r.p[i - 1], c = r.p[i], l = r.L[i] - r.L[i - 1];
      o.v += (306 * (c[1] - a[1]) / l - STEEP * (c[2] - a[2]) / l - .25 * o.v) * D_; o.s += o.v * D_; const f = Math.max(0, Math.min(1, (o.s - r.L[i - 1]) / l)); b.x = a[0] + (c[0] - a[0]) * f; b.y = a[1] + (c[1] - a[1]) * f; b.h = a[2] + (c[2] - a[2]) * f; b.z = b.h > 9 ? 1 : 0;
      if (!o.top && b.h >= o.hm - .5) { o.top = true; this.emit2('top'); this.emit(r.id) }
      if (o.s < 0) { const v = Math.max(50, -o.v); this.emit(r.id + ':back'); G0.free.call(this, r.p[0][0] - r.dir[0] * 2, (r.p[0][1] - r.dir[1] * 2) / A, -r.dir[0] * v, -r.dir[1] * v); b.z = r.from; b.h = r.from ? DECK : 0; r.cool = this.t + .25 }
      else if (o.s >= r.L[n - 1]) { const v = Math.max(60, o.v), q = r.p[n - 1], p = r.p[n - 2], d = Math.hypot(q[0] - p[0], q[1] - p[1]); G0.free.call(this, q[0], q[1] / A, (q[0] - p[0]) / d * v, (q[1] - p[1]) / d * v); b.z = r.to; b.h = r.to ? DECK : 0; this.emit2('off'); this.emit(r.id + ':end') }
      const was = b.st; b.st = 'rail*'; G0.sub.call(this, keys); b.st = was; return }                  // the flippers move meanwhile
    const z = b.z || 0, all = T.all = {walls: T.walls, circles: T.circles, zones: T.zones}, mine = q => q.z === 2 || (q.z || 0) === z; T.walls = all.walls.filter(mine); T.circles = all.circles.filter(mine); T.zones = all.zones.filter(mine); for (const f of T.flips) if ((f.z || 0) !== z) f.px += 9999;
    try { G0.sub.call(this, keys) } finally { Object.assign(T, all); T.all = null; for (const f of T.flips) if (f.px > 5000) f.px -= 9999 }
    if (b.st !== 'free') return;
    if (b.z === 1 && !(T.decks ?? []).some(P => within(P, b.x, b.y))) { b.z = 0; b.h = 0; this.emit2('fell'); this.emit('fell') }
    for (const r of T.rails ?? []) { if (!r.on || (b.z || 0) !== r.from || this.t < (r.cool || 0)) continue; const dx = b.x - r.p[0][0], dy = b.y - r.p[0][1], u = dx * r.dir[0] + dy * r.dir[1], w = Math.abs(dx * r.dir[1] - dy * r.dir[0]), v = b.vx * r.dir[0] + b.vy * r.dir[1];
      if (u > 0 && u < 12 && w < r.w && v > r.min) { this.enter(r, v); return } } }});
const api = {...FF, DECK, arc, COL, Builder, Game, Hand};
if (typeof module !== 'undefined') module.exports = api; else root.SF = api;
})(typeof window !== 'undefined' ? window : globalThis);
