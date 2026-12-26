// EIGHT WAYS' PLAY MODEL: ../../retro/play/engine.js plus the sea.
//   the sea     above the waterline the ball falls; below it, it floats UP. At the surface it bobs, and the CURRENT
//               carries it along, one way or the other (side: 1 to the right)
//   two ways    a flipper with `down` swings up if the ball is above it when its key is pressed, down if below
//   the dunk    Space: he smacks a floating ball under. Where it floats is where it goes: the middle, or down a lane
//   the push    a key when the ball floats where that key's fin is not: he kicks water at it from the other side, and it
//               goes the WAY THE KEY SAYS. One, and then he has to get his breath: `again` seconds.
//                `ready` says whether he has it
//   one way     a fin that swings one way only lets a ball by from its back: it plays the ball that comes to rest on it
//   breath      a ball under water has so long; then it goes flat and sinks
//   waves       one is seen on the horizon and is here SEA.come seconds later, along the whole surface at once: a ball that floats then is
//               tossed by a small one and ridden on by a big one. For half a second; before and after it is only colours
// Like its parent it proves a layout and a feel, not the 8088. World pixels and LINES in, true units inside.
(function (root) {
const FF = typeof module !== 'undefined' ? require('../../retro/play/engine.js') : root.FF;
const {A, HZ, R} = FF, SUB = 3, DT = 1 / HZ / SUB, G = 306, VMAX = 854, E = {metal: 0.45, rubber: 0.65, flip: 0.35, soft: 0.2}, D2R = Math.PI / 180;
// what the sea is made of, in one place, to be tuned. Units a second.
const SEA = {line: 308, lift: 150, drag: 0.55, bob: 3.2, drift: 60, flow: 46, up: 0.064, down: 0.12, dunk: 440, aim: 2.2, wait: 1.2, push: 110, again: 4.5, come: 2.65};

class Builder extends FF.Builder {
  // angles in degrees as on the glass: 0 right, 90 down. up / down: how far it swings each way (down 0: it only kicks up)
  fin(name, key, piv, len, rest, up, down, o = {}) { this.flips.push({name, key, px: piv[0], py: piv[1] * A, len, rest: rest * D2R, side: Math.cos(rest * D2R) > 0 ? 1 : -1, up: up * D2R, down: down * D2R, r0: 6, r1: 5, t: 0, w: 0, way: up ? 1 : -1, on: true, ...o}); return this }
  // a filled ellipse: whatever gets inside is put out of it
  hull(id, x, y, rx, ry, o = {}) { (this.hulls ??= []).push({id, x, y: y * A, rx, ry: ry * A, mat: 'metal', ...o}); return this }
  arc(x, y, rx, ry, a0, a1, n, o) { const p = []; for (let k = 0; k <= n; k++) { const a = (a0 + (a1 - a0) * k / n) * D2R; p.push([x + rx * Math.cos(a), y + ry * Math.sin(a)]) } return this.line(p, o) }
}

class Game extends FF.Game {
  constructor(make, seed = 1) { super(() => make(Builder), seed) }
  reset() { this.bumped = {}; this.show = null; this.under = 0; this.breath = 1; this.flat = false; this.waves = []; this.side = 1; this.pushed = -9; super.reset() }
  // how much of the ball is in the water, 0 to 1
  wet(y = this.b.y) { return Math.min(1, Math.max(0, (y + R - this.sea) / (2 * R))) }
  get sea() { return SEA.line * A }
  angle(f) { return f.rest - f.side * (f.t > 0 ? f.up : f.down) * f.t }
  wave(big) { this.waves.push({t: 0, d: this.side, big, hit: false}) }
  step(keys) { this.press = keys & ~this.last; const b = this.b, w = this.wet();
    if (this.press & 4 && b.st === 'free' && !this.over && this.t > (this.dunked || 0) + SEA.wait) { this.slap = this.t; if (w > 0 && w < 1 && b.x > 78 && b.x < 242) { this.dunked = this.t; b.vy = SEA.dunk; b.vx = (b.x - 160) * SEA.aim; this.emit2 = 'dunk' } else this.emit2 = 'smack' }
    if (b.st === 'free' && this.press & 3 && (this.press & 3) < 3 && w > 0 && w < 1 && !this.flat && this.ready) { const d = this.press & 1 ? -1 : 1, f = this.T.flips.find(q => q.key === (this.press & 3) && q.up && q.down), u = (f.px - b.x) * d;
      if (u > f.len + 10) {                                  // (over that key's own fin the key is the fin's; past its shoulder it would only push it out)
        const v = SEA.push; this.pushed = this.t; b.vx = d * Math.max(v, b.vx * d); this.pushd = d; this.emit2 = 'push' } }
    super.step(keys); if (this.emit2) { this.emit(this.emit2, this.pushd); this.emit2 = '' } }
  get ready() { return this.t > this.pushed + SEA.again }
  get dunking() { return this.t < (this.dunked ?? -9) + 0.22 }
  sub(keys) {
    const T = this.T, b = this.b;
    for (const f of T.flips) { if (!f.on) continue;
      if (this.press & f.key) { const rx = b.x - f.px, ry = b.y - f.py, a = this.angle(f), h = (ry * Math.cos(a) - rx * Math.sin(a)) * f.side; f.way = !f.down ? 1 : !f.up ? -1 : (b.st === 'free' && h > 0) ? -1 : 1 }
      if (this.dunking && f.up && f.down) f.way = -1; const want = keys & f.key || this.dunking && f.up && f.down ? f.way : 0, t0 = f.t, d = want - t0; f.t = t0 + Math.sign(d) * Math.min(Math.abs(d), DT / (want ? SEA.up : SEA.down)); f.a0 = f.a ?? this.angle(f); f.a = this.angle(f); f.w = (f.a - f.a0) / DT }
    this.press = 0;
    for (const m of T.movers) { const n = m.pts.length, u = (this.t / m.step) % n, k = Math.floor(u), q = m.pts[(k + 1) % n], f = u - k; m.x = m.pts[k][0] + (q[0] - m.pts[k][0]) * f; m.y = m.pts[k][1] + (q[1] - m.pts[k][1]) * f; m.dir = q[0] - m.pts[k][0]; if (m.cool > 0) m.cool -= DT }
    if (!this.show) for (const w of this.waves) { const was = w.t; w.t += DT; if (was < SEA.come && w.t >= SEA.come) this.emit('breaks', w) } if (this.waves.length && this.waves[0].t > SEA.come + 1.2) this.waves.shift();
    if (b.st === 'hold') { b.t -= DT; if (b.t <= 0) { b.st = 'free'; this.then(this) } return }
    if (b.st === 'carry') { const P = this.path, e = P.L[P.L.length-1]; P.s += P.v * DT; let i = 1; while (i < P.L.length - 1 && P.L[i] < P.s) i++;
      const f = Math.min(1, (P.s - P.L[i-1]) / (P.L[i] - P.L[i-1])); b.x = P.p[i-1][0] + (P.p[i][0]-P.p[i-1][0]) * f; b.y = P.p[i-1][1] + (P.p[i][1]-P.p[i-1][1]) * f; if (P.s >= e) { b.st = 'free'; this.then(this) } return }
    if (b.st !== 'free') return;
    // ---- the sea
    const s = this.wet(), was = this.under; let ax = 0, ay = G, k = 0.068;
    if (this.flat) { ay = s > 0 ? 60 : G; k = s ? 1.6 : k } else if (s > 0) { ay = G - (G + SEA.lift) * s; k += SEA.drag * s;
      if (s < 1) { if (Math.abs(b.vy) < 170) b.vy -= b.vy * SEA.bob * DT; ax = this.side * SEA.drift; if (b.vx * this.side > SEA.flow) ax = 0 } }
    this.under = s >= 1 ? 1 : s > 0 ? 0.5 : 0;
    if (was !== this.under) { if (this.under === 1) this.emit('dive'); else if (was === 0) { this.emit('splash', b.vy); if (Math.abs(b.vx) > 60) b.vx *= 0.8 } else if (was === 1) this.emit('surface') }
    for (const w of this.waves) if (!w.hit && s > 0 && s < 1 && w.t > SEA.come && w.t < SEA.come + 0.5) { w.hit = true; this.emit('wave', w); if (b.st !== 'free') return }
    b.vx += (ax - b.vx * k) * DT; b.vy += (ay - b.vy * k) * DT;
    const v = Math.hypot(b.vx, b.vy); if (v > VMAX) { b.vx *= VMAX / v; b.vy *= VMAX / v }
    b.x += b.vx * DT; b.y += b.vy * DT;
    for (const w of T.walls) { if (!w.on) continue; const dx = w.bx - w.ax, dy = w.by - w.ay, q = Math.min(1, Math.max(0, ((b.x - w.ax) * dx + (b.y - w.ay) * dy) / (dx*dx + dy*dy))), nx = b.x - w.ax - q*dx, ny = b.y - w.ay - q*dy, d = Math.hypot(nx, ny); if (d < R + w.r) this.hit(w, nx / (d || 1), ny / (d || 1), R + w.r - d) }
    for (const c of T.circles) { if (!c.on) continue; const nx = b.x - c.x, ny = b.y - c.y, d = Math.hypot(nx, ny); if (d < R + c.r) this.hit(c, nx / (d || 1), ny / (d || 1), R + c.r - d) }
    for (const c of T.hulls || []) { const rx = c.rx + R, ry = c.ry + R, u = (b.x - c.x) / rx, v = (b.y - c.y) / ry, q = Math.hypot(u, v); if (q < 1) { let nx = u / rx, ny = v / ry; const n = Math.hypot(nx, ny) || 1; nx = q ? nx / n : 0; ny = q ? ny / n : 1; const f = (1 / (q || 1) - 1) * Math.hypot(b.x - c.x, b.y - c.y); this.hit(c, nx, ny, Math.min(6, f + .01)) } }
    for (const m of T.movers) if (m.on && m.cool <= 0) { const nx = b.x - m.x, ny = b.y - m.y, d = Math.hypot(nx, ny); if (d < R + m.r) { m.cool = 0.6; this.hit({mat: 'rubber', id: m.id, soft: 1, kick: m.kick || 0}, nx / (d || 1), ny / (d || 1), 0) } }
    if (!this.flat) for (const f of T.flips) { if (!f.on || this.dunking && f.up && f.down) continue; const ca = Math.cos(f.a), sa = Math.sin(f.a), rx = b.x - f.px, ry = b.y - f.py, q = Math.min(1, Math.max(0, (rx*ca + ry*sa) / f.len)), nx = rx - ca*f.len*q, ny = ry - sa*f.len*q, d = Math.hypot(nx, ny), rad = R + f.r0 + (f.r1 - f.r0) * q;
      if (!(f.up && f.down)) { const back = (ry * ca - rx * sa) * f.side * (f.up ? 1 : -1) > 0; if (d >= rad) f.by = back; else if (f.by) continue }
      if (d < rad) { const ux = nx / (d || 1), uy = ny / (d || 1), cx = rx - ux * R, cy = ry - uy * R, sx = -f.w * cy, sy = f.w * cx, rv = (b.vx - sx) * ux + (b.vy - sy) * uy; b.x += ux * (rad - d); b.y += uy * (rad - d);
        if (rv < 0) { const j = -(1 + (rv < -40 ? E.flip : 0)) * rv; b.vx += ux * j; b.vy += uy * j; if (Math.abs(f.w) > 1 && (keys & f.key)) { this.touch = this.t; this.emit('flip', f.name) } } } }
    for (const z of T.zones) { const i = z.on !== false && b.x > z.x0 && b.x < z.x1 && b.y > z.y0 && b.y < z.y1; if (i && !z.inside && b.st === 'free') { z.inside = true; this.emit(z.id) } else z.inside = i } }
  hit(w, nx, ny, pen) { const b = this.b; b.x += nx * pen; b.y += ny * pen; const rv = b.vx * nx + b.vy * ny;
    if (rv < 0) { const j = -(1 + (rv < -25 ? E[w.mat] ?? 0.45 : 0)) * rv; b.vx += nx * j; b.vy += ny * j; if (w.kick && (w.away || rv < -(w.min || 20))) { if (w.away) { if (b.vx * w.away < w.kick) b.vx = w.away * w.kick; b.vy = Math.max(b.vy, 40) } else { b.vx += nx * w.kick; b.vy += ny * w.kick } } }   // away: he bats it that way and down, to the water, never back where it came from
    if (w.id && (rv < -14 || w.soft)) { const k = w.id + (w.n ?? ''), was = (this.bumped ??= {})[k]; if (!(this.t - was < 0.3)) this.emit(w.id, w.n); this.bumped[k] = this.t } }        // one bump is one bump
}

// A script that plays: it flips when the ball is where a fin can kick it, at a moment that varies; `miss` is the share
// of the balls it does not react to at all. It aims at nothing.
class Auto {
  constructor(g, seed, miss = 0) { this.g = g; this.r = seed * 7919 + 1; this.miss = miss; this.s = g.T.flips.map(() => ({hold: 0, rest: 0, at: 0, near: false})); this.wait = 0 }
  rnd() { this.r = (this.r * 1103515245 + 12345) % 2147483648; return this.r / 2147483648 }
  keys() { const g = this.g, b = g.b; let k = 0;
    if (b.st === 'wait') { if (!this.pull) this.pull = 20 + this.rnd() * 130 | 0; if (--this.pull > 1) return 1; if (this.pull === 1) return 0; this.pull = 0; return 0 }
    // the push: past a fin's shoulder, that side's key, after a moment to see it, and again as long as it takes
    const edge = b.st === 'free' && !g.flat && g.wet() > 0 && g.wet() < 1 && !this.nopush ? (b.x < 84 ? 2 : b.x > 236 ? 1 : 0) : 0;
    if (!edge) this.edge = 0; else { if (this.edge !== edge) { this.edge = edge; this.see = g.t + .2 + this.rnd() * .4; this.blind = this.rnd() < this.miss } if (!this.blind && g.ready && g.t > this.see) { if (g.t > this.see + .08) this.see = g.t + .3 + this.rnd() * .3; return edge } return 0 }
    if (this.dunk) k |= this.dunk(g) ? 4 : 0;
    g.T.flips.forEach((f, i) => { const s = this.s[i]; if (s.hold > 0) { s.hold--; k |= f.key; if (!s.hold) s.rest = 14; return } if (s.rest > 0) { s.rest--; return } if (b.st !== 'free' || !f.on) return;
      const a = f.a ?? f.rest, rx = b.x - f.px, ry = b.y - f.py, u = rx * Math.cos(a) + ry * Math.sin(a), h = -(ry * Math.cos(a) - rx * Math.sin(a)) * f.side, above = h > 0;
      const near = u > 6 && u < f.len + 6 && (above ? f.up && h < 30 : f.down && h > -30);
      if (near && !s.near) { s.at = 6 + this.rnd() * (f.len - 4); if (this.aim) s.at = this.aim(f, above, s.at); s.skip = this.rnd() < this.miss; s.n = 0 } s.near = near; if (!near || s.skip) return; s.n++;
      const out = b.vx * f.side < 0; if ((out ? u < s.at : u > s.at) || s.n > 40) { k |= f.key; s.hold = 20 } }); return k }
}
const api = {...FF, SEA, Builder, Game, Auto};
if (typeof module !== 'undefined') module.exports = api; else root.OF = api;
})(typeof window !== 'undefined' ? window : globalThis);
