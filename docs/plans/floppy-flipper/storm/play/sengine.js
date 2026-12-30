// SUPERCELL's PLAY MODEL: ../../retro/play/engine.js plus what these layouts need, and one source for what is SOLID and what is DRAWN.
//   T.art     every rail, post, target and insert, for the renderer (../photo/) as well as for the ball
//   states    'ride', 'road', 'cloud', 'serve': the ball is somebody else's; a table's tick() moves it. b.r is its size, b.hide that it is behind something
//   wind      T.wind(g, x, line) -> a push across, in true units a second a second
//   weather   lightning is FLASH TO BANG: a flash lights a place, and there are so many seconds until the thunder; rain floods the ditches: an outlane gives the ball back
// Like its parent it proves a layout, not the 8088. World pixels and LINES in, true units inside.
(function (root) {
const FF = typeof module !== 'undefined' ? require('../../retro/play/engine.js') : root.FF;
const {A, HZ, R} = FF, D = Math.PI / 180;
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
const api = {...FF, arc, COL, Builder, Game, Hand};
if (typeof module !== 'undefined') module.exports = api; else root.SF = api;
})(typeof window !== 'undefined' ? window : globalThis);
