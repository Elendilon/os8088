// Plays a FIRESIDE document (docs/FIRESIDE-SPEC.md 5) as the 8088's engine does: indices, a table of 256
// colours rewritten a step at a time, poses, and the script. One Player a canvas.
const unz = async (s) => {
  const b = Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
  return new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
};
const MS = (s) => s * 1000;

class Player {
  constructor(canvas, onsfx) {
    this.cv = canvas; this.H = 200; canvas.width = 320; canvas.height = 200;
    this.cx = canvas.getContext('2d');
    this.im = this.cx.createImageData(320, 200);
    this.onsfx = onsfx || (() => {});
    this.pal = new Float32Array(768); this.lut = new Uint32Array(256);
    this.rnd = Math.random;
  }
  async load(doc) {
    const d = { ...doc };
    d.plate = await unz(doc.plate);
    d.art = {};
    for (const z in doc.art) {
      const a = doc.art[z];
      d.art[z] = { ...a, rgb: await Promise.all(a.rgb.map(unz)), glow: a.glow ? await Promise.all(a.glow.map(unz)) : null };
      d.art[z].on = new Set(a.flick || []);
    }
    d.runs = await Promise.all(doc.runs.map(async (r) => ({ ...r, rgb: await Promise.all(r.rgb.map(unz)) })));
    d.clips = await Promise.all(doc.clips.map(async (c) => ({ ...c, px: await unz(c.px) })));
    const H = d.view || 200;                             // (a card of apps/postcard: 240 lines)
    if (H !== this.H) { this.H = this.cv.height = H; this.im = this.cx.createImageData(320, H); }
    this.d = d; this.reset();
  }
  reset() {
    const d = this.d;
    this.px = d.plate.slice(); this.t = 0; this.pc = 0; this.jumps = []; this.until = 0; this.block = null;
    this.cam = d.views && d.views.length ? d.views[d.views.length - 1][1] : d.lines - this.H;
    const first = (d.script || []).find((c) => c[0] === 'cam');
    if (first) this.cam = Math.min(d.lines - this.H, (d.script[0][0] === 'cam') ? first[1] : this.cam);
    this.move = null; this.mood = { a: 0, b: 0, f: 1, t0: 0, t1: 1 }; this.fade = { a: 1, b: 1, t0: 0, t1: 1 };
    this.rs = {}; for (const r of d.runs) this.rs[r.name] = { ms: r.ms, at: 0, k: 0, t: 0 };
    this.cs = {}; for (const c of d.clips) this.cs[c.name] = { c, hold: c.hold, seq: c.hold, i: -1, next: 0, q: [], pose: 0, idle: !c.hold };
    this.flickAt = 0; this.gen = (this.gen || 0) + 1;
  }
  pose(s, k) {
    const { c } = s; if (s.pose === k) return; s.pose = k;
    const n = c.w * c.h; let p = k * n, p0 = 0;
    for (let y = 0; y < c.h; y++) {
      let o = (c.y + y) * 320 + c.x;
      for (let x = 0; x < c.w; x++, p++, p0++, o++) if (this.changes(c)[p0]) this.px[o] = c.px[p];
    }
  }
  changes(c) {                                        // the pixels any pose of the clip changes: no others are its own
    if (c.ch) return c.ch;
    const n = c.w * c.h; c.ch = new Uint8Array(n);
    for (let k = 1; k < c.poses; k++) for (let i = 0; i < n; i++) if (c.px[k * n + i] !== c.px[i]) c.ch[i] = 1;
    return c.ch;
  }
  clips(t) {
    for (const nm in this.cs) {
      const s = this.cs[nm]; let guard = 60;
      if (s.idle) { if (!s.q.length && !s.hold) continue; s.idle = false; s.i = -1; s.next = t; s.seq = null; }
      while (t >= s.next && guard--) {
        const seq = s.seq && s.c.seqs[s.seq];
        if (!seq || s.i + 1 >= seq.length) {
          if (s.job) { s.job.done = true; s.job = null; }
          if (s.q.length) { s.job = s.q.shift(); s.seq = s.job.seq; } else s.seq = s.hold;
          s.i = -1;
          if (!s.seq) { this.pose(s, 0); s.idle = true; break; }
          if (!s.c.seqs[s.seq]) { console.warn('no sequence', nm, s.seq); s.seq = null; s.idle = true; break; }
        }
        s.i++;
        const [k, ms] = s.c.seqs[s.seq][s.i];
        this.pose(s, k); s.next += ms; if (s.next < t - 1000) s.next = t;
      }
    }
  }
  script(t) {
    const d = this.d; let guard = 200;
    while (guard-- && d.script && d.script.length) {
      if (this.block) { if (!this.block()) return; this.block = null; }
      while (this.jumps.length && this.jumps[this.jumps.length - 1].at === this.pc) {
        const j = this.jumps[this.jumps.length - 1];
        if (j.loop && j.left > 0) { j.left--; this.pc = j.to; break; }
        this.jumps.pop(); if (!j.loop) this.pc = j.to;
      }
      if (this.pc >= d.script.length) { this.pc = 0; this.loops = (this.loops || 0) + 1; }
      const c = d.script[this.pc++], [op, a, b] = c;
      const cam = () => { this.move = { a: this.cam, b: a, t0: t, t1: t + MS(b) }; };
      if (op === 'cam') { cam(); const m = this.move; this.block = () => this.t >= m.t1; }
      else if (op === 'pan') cam();
      else if (op === 'wait') { const e = t + MS(a); this.block = () => this.t >= e; }
      else if (op === 'play' || op === 'playw') { const j = { seq: b }; if (this.cs[a]) { this.cs[a].q.push(j); if (op === 'playw') this.block = () => j.done; } }
      else if (op === 'loop') { if (this.cs[a]) this.cs[a].hold = b; }
      else if (op === 'state') { const r = this.rs[a]; if (r) r.k = b; }
      else if (op === 'rate') { const r = this.rs[a]; if (r) { r.ms = b; r.t = t; } }
      else if (op === 'mood') { this.mood = { a: this.mood.b, b: d.moods.indexOf(a), t0: t, t1: t + MS(b) + 1 }; }
      else if (op === 'fade') { this.fade = { a: a === 'out' ? 1 : 0, b: a === 'out' ? 0 : 1, t0: t, t1: t + MS(b) + 1 }; const e = this.fade.t1; this.block = () => this.t >= e; }
      else if (op === 'sfx') this.onsfx(a);
      else if (op === 'maybe') { if (this.rnd() * 100 >= a) this.pc += b; }
      else if (op === 'oneof') { const q = c.slice(1), k = Math.floor(this.rnd() * q.length); let at = this.pc; for (let i = 0; i < k; i++) at += q[i]; const all = q.reduce((x, y) => x + y, 0); this.jumps.push({ at: at + q[k], to: this.pc + all, left: 1 }); this.pc = at; }
      else if (op === 'times') { const k = Array.isArray(a) ? a[0] + Math.floor(this.rnd() * (a[1] - a[0] + 1)) : a; if (k < 1) this.pc += b; else this.jumps.push({ at: this.pc + b, to: this.pc, end: this.pc + b, left: k - 1, loop: true }); }
      else if (op === 'song') { const w = this.song && this.song(); if (w) this.block = w; }
      else if (op === 'scene') { this.next = a; if (this.onscene) { this.onscene(a); return; } }
    }
  }
  colours(t) {
    const d = this.d, P = this.pal, zone = d.split ? (this.cam < (d.split[0] + d.split[1] - this.H) / 2 ? 'top' : 'low') : null;
    const m = this.mood, f = Math.min(1, Math.max(0, (t - m.t0) / (m.t1 - m.t0))), A = m.a, B = m.b;
    let lv = 0;
    if (d.flicker) lv = d.flicker.levels[Math.floor(t / d.flicker.ms) % d.flicker.levels.length] / 8;
    for (const z of ['common', zone]) {
      const a = z && d.art[z]; if (!a) continue;
      for (let i = 0; i < a.n; i++) for (let k = 0; k < 3; k++) {
        const j = i * 3 + k; let v = a.rgb[A][j] * (1 - f) + a.rgb[B][j] * f;
        if (a.glow && a.on.has(a.first + i)) v += (a.glow[A][j] * (1 - f) + a.glow[B][j] * f - v) * lv;
        P[(a.first + i) * 3 + k] = v;
      }
    }
    for (const r of d.runs) {
      const s = this.rs[r.name];
      if (r.kind === 'cycle' && s.ms) { const n = Math.floor((t - s.t) / s.ms); if (n > 0) { s.k += n; s.t += n * s.ms; } }
      if (r.zone && r.zone !== zone) continue;
      const len = r.seq ? r.seq.length : r.frames, q = ((s.k % len) + len) % len, k = r.seq && r.kind === 'cycle' ? r.seq[q] : q, o = k * r.n * 3;
      for (let j = 0; j < r.n * 3; j++) P[r.start * 3 + j] = r.rgb[A][o + j] * (1 - f) + r.rgb[B][o + j] * f;
    }
    const g = this.fade, ff = g.a + (g.b - g.a) * Math.min(1, Math.max(0, (t - g.t0) / (g.t1 - g.t0))), q = ff * 255 / 63;
    for (let i = 0; i < 256; i++) this.lut[i] = 0xff000000 | (Math.round(P[i * 3 + 2] * q) << 16) | (Math.round(P[i * 3 + 1] * q) << 8) | Math.round(P[i * 3] * q);
  }
  frame(dt) {
    if (!this.d) return;
    this.t += Math.min(dt, 120); const t = this.t;
    if (!this.hand) this.script(t);
    if (this.move && !this.hand) {
      const m = this.move, f = Math.min(1, (t - m.t0) / Math.max(1, m.t1 - m.t0)), e = f * f * (3 - 2 * f);
      this.cam = Math.round(m.a + (m.b - m.a) * e); if (f >= 1) this.move = null;
    }
    this.clips(t); this.colours(t); this.draw();
  }
  draw() {
    const out = new Uint32Array(this.im.data.buffer), o = Math.max(0, Math.min(this.d.lines - this.H, this.cam)) * 320;
    for (let i = 0; i < 320 * this.H; i++) out[i] = this.lut[this.px[o + i]];
    this.cx.putImageData(this.im, 0, 0);
  }
}
if (typeof module !== 'undefined') module.exports = { Player };
