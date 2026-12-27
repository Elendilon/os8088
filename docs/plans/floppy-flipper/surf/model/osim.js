/* EIGHT WAYS' model, in JavaScript: OSim over ../../sim/ffsim.js, as osim.py is over ../../sim/ffsim.py.
 *
 * osim.py IS THE REFERENCE. This is its port, line for line, in the same order and under the same names, and
 * it is checked, not trusted:   python3 otrace.py && node otrace.js
 *
 * In a page: load ../../sim/ffsim.js, then this. table = eightways.table.json with table.data[name] a Uint8Array;
 * K = osim.build_constants(rate, table); TAB = ffsim.tables(). No float and no divide is in the model.
 */
(function (root) {
  "use strict";
  var FF = typeof module !== "undefined" && module.exports ? require("../../sim/ffsim.js").FFSim : root.FFSim;
  var K_LEFT = 1, K_RIGHT = 2, K_PLUNGE = 4;
  var ST_PLAY = 0, ST_WAIT = 1, ST_CARRY = 2, ST_OVER = 4, ST_HOLD = 5;
  var H_NONE = 0, H_GONDOLA = 1, H_HANG = 2, H_SUNSET = 3, H_SPOUT = 4, H_GOLD = 5, H_PEARL = 6, H_SCOOP = 7, H_HOOK = 8, H_FLAT = 9,
    H_GAMEOVER = 10, H_SHUT = 11;
  var CLIP_NAMES = ["", "gondola", "hang", "sunset", "spout", "gold", "pearl", "scoop", "hook", "flat", "gameover"];
  var LEFT3 = 4, RIGHT3 = 5;
  var PELICAN = 0, BOY = 1, DIVER = 2, BOAT = 3, CLAM = 4, MORAY = 5;
  var NEED = [2, 2, 2, 1, 1, 1];
  var URCHIN = 0, CRAB = 1, FLAT = 2;
  var P_URCHIN = 0, P_CRAB = 1, P_TOSSL = 2, P_TOSSR = 3, P_SPOUTL = 4, P_SPOUTR = 5, P_HOLE = 6, P_FLAT = 7, P_RIDE = 8;
  var B_GONDOLA = 1, B_GULL = 2, B_THIEF = 16, B_PELICAN = 32, B_BOY = 64, B_BOOM = 128, B_EYE = 256, B_BOAT = 512, B_MORAY = 1024, B_DIVER = 2048;
  var W_BIG = 1, W_RIGHT = 2, W_HIT = 4;
  var TH_NONE = 0, TH_GOES = 1, TH_FLIES = 2, TH_HOME = 3;
  var EV = {LAUNCH: FF.EV.LAUNCH, SERVE: FF.EV.SERVE, FLIP: FF.EV.FLIP, SAVED: FF.EV.SAVED, GAMEOVER: FF.EV.OVER};
  ("PUSH DUNK SMACK SPLASH DIVE SURFACE SWELL BREAKS WAVE RIDE TURN GULL GONDOLA PELICAN BOY DIVER BOOM EYE BOAT MORAY SHUT THROW LIT " +
    "AGAIN SUN SUNEND KNOCK ABOARD JACKPOT MORE FIN HANG HANGEND TOSS GOLD PEARL STIR SPOUT STEAL AWAY CAUGHT EXTRA SHOAL FED SCOOP " +
    "BOTTLE LETTER DROP SPLAT CLEAN FLAT LOST BALL").split(" ").forEach(function (n, i) { EV[n] = i + 41; });
  var EV_NAMES = {};
  Object.keys(EV).forEach(function (k) { EV_NAMES[EV[k]] = k; });
  var SCORE_MAX = 9999999, MANY = 99;
  var BANDS = [[4, 5], [2, 3], [0, 1], [6, 7]];

  function r14(v) { return (v + 8192) >> 14; }
  function r16(v) { return (v + 32768) >> 16; }
  function r8(v) { return (v + 128) >> 8; }
  function shr(v, n) { return v >= 0 ? v >> n : -((-v) >> n); }
  function mul16(v) { return Math.floor(v * 54613 / 65536); }     // (the one product that passes 31 bits: the machine's mul is unsigned)
  function l6(y) { return mul16(y >> 2); }

  function part(v, L) {
    var s = 0, i;
    for (i = 0; i < L.length; i++) s += L[i] >= 0 ? v >> L[i] : v << -L[i];
    return s;
  }

  function OSim(table, K, TAB, seed) {
    var t = table, D = t.data, i, p;
    this.T = t;
    this.K = K;
    this.SIN = TAB.SIN;
    this.ATAN = TAB.ATAN;
    this.COS = new Array(1024);
    for (i = 0; i < 1024; i++) this.COS[i] = this.SIN[(i + 256) & 1023];
    this.COLS = t.cols; this.ROWS = t.rows;
    this.MAP0 = D.map0; this.REGS = D.regions;
    this.NORMX = t.normals.map(function (n) { return n[0]; });
    this.NORMY = t.normals.map(function (n) { return n[1]; });
    this.R = t.regions;
    this.FL = [];
    for (i = 0; i < 8; i++) {
      var f = t.flippers[i], F = {}, xs = [0], ys = [0], a, pad = K.FBOX_PAD;
      Object.keys(f).forEach(function (k) { F[k] = f[k]; });
      F.key = f.key === "L" ? K_LEFT : K_RIGHT;
      F.side = f.key === "L" ? 1 : -1;
      for (p = 0; ; p += 4) {
        if (p > F.swing) p = F.swing;
        a = (F.rest + F.dir * p) & 1023;
        xs.push(r14(F.len * this.COS[a]));
        ys.push(r14(F.len * this.SIN[a]));
        if (p === F.swing) break;
      }
      F.bx0 = Math.min.apply(null, xs) - pad; F.bx1 = Math.max.apply(null, xs) + pad;
      F.by0 = Math.min.apply(null, ys) - pad; F.by1 = Math.max.apply(null, ys) + pad;
      this.FL.push(F);
    }
    f = this.FL;
    this.BAND = BANDS.map(function (b) {
      return [Math.min(f[b[0]].py + f[b[0]].by0, f[b[1]].py + f[b[1]].by0), Math.max(f[b[0]].py + f[b[0]].by1, f[b[1]].py + f[b[1]].by1)];
    });
    this.reset(seed === undefined ? 1 : seed);
  }

  var P = OSim.prototype = Object.create(FF.Sim.prototype);
  P.constructor = OSim;

  // ------------------------------------------------------------ state ---
  P.reset = function (seed) {
    var K = this.K, n;
    this.t = 0;
    this.seed = (seed === undefined ? 1 : seed) & 0xFFFF;
    this.x = this.y = this.vx = this.vy = 0;
    this.fx = this.fy = 0;
    this.level = 0;
    this.hitdrop = -1;
    this.drops = 0;
    this.wet = 0;
    this.state = ST_WAIT;
    this.timer = 0;
    this.hold = H_NONE;
    this.clip = H_NONE;
    this.clipon = 0;
    this.charge = 0;
    this.path = this.leg = this.legn = 0;
    this.tx = this.ty = 0;
    this.dx = this.dy = 0;
    this.fp = this.FL.map(function (F) { return F.home; });
    this.fd = [0, 0, 0, 0, 0, 0, 0, 0];
    this.fside = [0, 0, 0, 0, 0, 0, 0, 0];
    this.fup = 0;
    this.fdown = 0;
    this.fon = 3;
    this.band = 0;
    this.keys = this.lastkeys = 0;
    this.reg = 0;
    this.reverts = 0;
    this.struck = 0;
    this.ev = [];
    this.dunk_n = 0;
    this.air = K.AIR;
    this.nip = 0;
    this.waves = [0, 0];
    this.wavef = [0, 0];
    this.bump0 = this.bump1 = this.bump2 = 0;
    this.beat = 0;
    this.lap = 0;
    this.gx = [0, 0, 0];
    this.gy = [0, 0, 0];
    this.th = TH_NONE;
    this.thn = 0;
    this.thk = 0;
    this.hx = this.hy = 0;
    this.divek = 0;
    this.divel = 0;
    this.dvx = this.T.diver.pts[0][0]; this.dvy = this.T.diver.pts[0][1];
    this.shk = 0;
    this.shd = 0;
    this.shx = this.shy = 0;
    this.botx = 0;
    this.dirt = 0;
    this.dropx = this.dropy = this.dropv = 0;
    // the rules' state
    this.tenth = K.TENTH;
    this.score = 0;
    this.ball = 1;
    this.balls = 3; // a game's (the options: FLIPPER-SPEC 95.5)
    this.got = 0;
    this.blows = [0, 0, 0];
    this.gulls = 0;
    this.sunlap = 0;
    this.suns = this.rides = this.pearls = this.golds = this.spouts = 0;
    this.whale = 0;
    this.pot = 2;
    this.top = 0;
    this.fed = 0;
    this.caught = 0;
    this.extra = 0;
    this.first = 0;
    this.lit = 0;
    this.saved = 0;
    this.setn = 0;
    this.safe_t = this.hang_t = this.sun_t = this.turn_t = this.push_t = this.smack_t = this.boat_t = this.dive_t = 0;
    this.dirt_t = this.splat_t = 0;
    this.toss_t = [0, 0];
    this.set_t = K.SET_FIRST;
    this.shoal_t = K.SHOAL_FIRST;
    this.thief_t = K.THIEF_FIRST;
    this.shoals = this.rnd(2);
    this.letters = this.rnd(5);
    this.botn = 0;
    this.side = this.rnd(2) ? 1 : -1;
    for (n = 0; n < 3; n++) this.gull_place(n);
    this.serve(0);
  };

  P.rnd = function (n) {
    this.seed = (this.seed * 25173 + 13849) & 0xFFFF;
    return ((this.seed >> 8) * n) >> 8;
  };

  // ----------------------------------------------------------- lookups --
  P.cell = function (level, x, y) {
    var cx = x >> 9, row = l6(y) >> 7;
    if (cx < 0 || cx >= this.COLS || row < 0) return 0x40 | 16;
    if (row >= this.ROWS) row = this.ROWS - 1;
    return this.MAP0[row * this.COLS + cx];
  };
  P.region = function (x, y) {
    var i = ((l6(y) >> 6) >> 2) * 80 + (x >> 10);
    if (i < 0 || i >= 12800) return 0;
    return this.REGS[i];
  };
  P.emit = function (code, arg) {
    if (code === FF.EV.BUMPER) this.struck = this.R.BUMPER1 + arg;
    else if (code === FF.EV.STANDUP) this.struck = this.R.STANDUP1 + arg;
    else this.ev.push(code << 8 | (arg || 0));
  };
  P.depth = function (y) {
    if (y <= this.T.wet0) return 0;
    return y < this.T.wet1 ? 1 : 2;
  };
  P.force = function (ax, ay) {
    var v = this.fx + ax;
    this.fx = v & 255;
    this.vx += v >> 8;
    v = this.fy + ay;
    this.fy = v & 255;
    this.vy += v >> 8;
  };

  // ------------------------------------------------------------- fins ---
  P.fins_move = function (keys) {
    var press = keys & ~this.lastkeys, up = 0, i, F, p0, home, a, w, hit, to, W, p;
    if (!this.fup && !(keys & (K_LEFT | K_RIGHT)) && !this.dunk_n) return;
    for (i = 0; i < 8; i++) {
      F = this.FL[i];
      p0 = this.fp[i];
      home = F.home;
      if (i < 2) {
        if (press & F.key) {
          this.fdown &= ~(1 << i);
          if (this.state === ST_PLAY) {
            a = (F.rest + F.dir * p0) & 1023;
            w = r14((this.y - F.py) * this.COS[a] - (this.x - F.px) * this.SIN[a]);
            if ((i === 0 ? w : -w) > 0) this.fdown |= 1 << i;
          }
        }
        hit = 1;
        if (this.dunk_n) {
          to = 0;
          this.fdown |= 1 << i;
        } else if (keys & F.key) {
          to = this.fdown >> i & 1 ? 0 : F.swing;
        } else {
          to = home;
          hit = 0;
        }
      } else {
        hit = (keys & F.key) && (this.fon >> i & 1);
        to = hit ? F.swing : 0;
      }
      if (p0 === to) {
        this.fd[i] = 0;
        if (p0 !== home) up = 1;
        continue;
      }
      W = this.K.STROKE[i];
      if (to > p0) {
        w = p0 >= home ? W[hit ? 0 : 2] : W[hit ? 1 : 3];
        p = p0 + w;
        if (p > to) p = to;
      } else {
        w = p0 > home ? W[hit ? 0 : 2] : W[hit ? 1 : 3];
        p = p0 - w;
        if (p < to) p = to;
      }
      this.fp[i] = p;
      this.fd[i] = p - p0;
      up = 1;
    }
    this.fup = up;
  };

  P.flipper_hit = function (i) {
    var K = this.K, F = this.FL[i], rx = this.x - F.px, ry = this.y - F.py;
    if (rx < F.bx0 || rx > F.bx1 || ry < F.by0 || ry > F.by1) {
      this.fside[i] = 0;
      return;
    }
    var a = (F.rest + F.dir * this.fp[i]) & 1023, c = this.COS[a], s = this.SIN[a];
    var u = r14(rx * c + ry * s), wv = r14(ry * c - rx * s), aw = wv >= 0 ? wv : -wv, ln = F.len;
    var side = this.fside[i], sn = wv >= 0 ? 1 : -1, hit = 0, nx = 0, ny = 0, depth = 0, r;
    if (u >= 0 && u <= ln) {
      r = F.rb - r16(u * F.taper);
      if (side !== 0 && sn !== side && (F.both || side === F.dir)) {
        sn = side;
        depth = r + aw;
        hit = 1;
      } else if (aw < r + K.SKIN) {
        if (!F.both && (side || sn) !== F.dir) {
          this.fside[i] = -F.dir;
          return;
        }
        depth = aw < r ? r - aw : 0;
        hit = 1;
      }
      this.fside[i] = sn;
      if (hit) {
        nx = sn > 0 ? -s : s;
        ny = sn > 0 ? c : -c;
      }
    } else {
      var du = u;
      r = F.rb;
      if (u > 0) {
        du = u - ln;
        r = F.rt;
      }
      var ad = du >= 0 ? du : -du;
      if (ad < r && aw < r && du * du + wv * wv < r * r) {
        if (!F.both && (side || sn) !== F.dir) {
          this.fside[i] = -F.dir;
          return;
        }
        var dxw = r14(du * c - wv * s), dyw = r14(du * s + wv * c), n = this.dir64(dxw, dyw);
        nx = this.NORMX[n];
        ny = this.NORMY[n];
        depth = r - r14(dxw * nx + dyw * ny);
        if (depth < 0) depth = 0;
        hit = 1;
        this.fside[i] = 0;
      } else {
        this.fside[i] = F.both ? 0 : sn;
      }
    }
    if (!hit) return;
    var fd = this.fd[i], wk = F.dir * fd * K.K_W, vsx = r16(-ry * wk), vsy = r16(rx * wk);
    var vn = r14((this.vx - vsx) * nx + (this.vy - vsy) * ny);
    if (vn < 0) {
      var j = vn > -K.FLIP_REST ? vn : r8(vn * (256 + K.E_FLIP));
      this.vx -= r14(j * nx);
      this.vy -= r14(j * ny);
      if (fd) {
        if (this.keys & F.key) this.emit(EV.FLIP, i);
      } else if (vn > -K.REST_V && this.vx > -K.CREEP_V && this.vx < K.CREEP_V) {
        if (nx > 0) this.vx += 2;
        else if (nx < 0) this.vx -= 2;
        else if (c >= 0) this.vx += 2;
        else this.vx -= 2;
      }
    }
    this.x += r14(depth * nx);
    this.y += r14(depth * ny);
  };

  // --------------------------------------------------- what goes about ---
  P.disc_hit = function (x, y, r, e, kick, soft) {
    var K = this.K, dx = this.x - x, dy = this.y - y;
    if (dx <= -r || dx >= r || dy <= -r || dy >= r || dx * dx + dy * dy >= r * r) return 0;
    var n = this.dir64(dx, dy), nx = this.NORMX[n], ny = this.NORMY[n], vn = r14(this.vx * nx + this.vy * ny), j, d;
    if (vn < 0) {
      j = vn > -K.REST_V ? vn : r8(vn * (256 + e));
      if (vn < -K.KICK_AT) j -= kick;
      this.vx -= r14(j * nx);
      this.vy -= r14(j * ny);
    }
    if (soft) return 1;
    d = r - r14(dx * nx + dy * ny);
    if (d > 0) {
      this.x += r14(d * nx);
      this.y += r14(d * ny);
    }
    return vn <= -K.KICK_MIN ? 1 : 0;
  };
  P.gull_place = function (n) {
    var g = this.T.gulls, a = ((this.lap + n * this.K.THIRD) & 0xFFFF) >> 6;
    this.gx[n] = g.x + r14(this.COS[a] * g.rx);
    this.gy[n] = g.y + r14(this.SIN[a] * g.ry);
  };
  P.gull_moves = function (n) {
    var K = this.K, T = this.T, k, f;
    if (this.th === TH_NONE || n !== this.thn) {
      this.gull_place(n);
      return;
    }
    if (this.held_clip()) return;
    this.thk += 1;
    k = this.thk;
    if (this.th === TH_GOES) {
      if (k < K.GO) {
        this.gx[n] += this.hx;
        this.gy[n] += this.hy;
      } else {
        this.gx[n] = T.pier[0]; this.gy[n] = T.pier[1];
        this.th = TH_FLIES;
        this.thk = 0;
      }
    } else if (this.th === TH_FLIES) {
      if (k > K.FLY) {
        this.hx = T.off[0]; this.hy = T.off[1];
        this.gx[n] = this.hx;
        this.gy[n] = this.hy;
        this.th = TH_HOME;
        this.thk = 0;
        this.thief_t = K.THIEF_T;
        this.emit(EV.AWAY);
      } else {
        this.gx[n] = T.pier[0] - k * K.FLY_X;
        this.gy[n] = T.pier[1] - r14(this.SIN[((k * K.FLY_A) & 0xFFFF) >> 6] * K.FLY_RA) + r14(this.SIN[((k * K.FLY_B) & 0xFFFF) >> 6] * K.FLY_RB);
      }
    } else {
      this.gull_place(n);
      if (k < K.HOME) {
        f = k * K.HOME_R;
        this.gx[n] = this.hx + (((this.gx[n] - this.hx) * f) >> 15);
        this.gy[n] = this.hy + (((this.gy[n] - this.hy) * f) >> 15);
      } else {
        this.th = TH_NONE;
      }
    }
  };
  P.steal = function () {
    var px = this.T.pier[0], py = this.T.pier[1], best = 0x7FFF, n, dx, dy, d;
    for (n = 0; n < 3; n++) {
      dx = this.gx[n] - px;
      dy = this.gy[n] - py;
      d = (dx >= 0 ? dx : -dx) + (dy >= 0 ? dy : -dy);
      if (d < best) {
        best = d;
        this.thn = n;
      }
    }
    n = this.thn;
    this.th = TH_GOES;
    this.thk = 0;
    this.hx = r16((px - this.gx[n]) * this.K.GO_R);
    this.hy = r16((py - this.gy[n]) * this.K.GO_R);
    this.emit(EV.STEAL, n);
  };
  P.diver_moves = function () {
    var K = this.K, d;
    this.divek += 1;
    if (this.divek < K.DIVE_N) {
      d = K.DIVE[this.divel];
      this.dvx += d[0];
      this.dvy += d[1];
      return;
    }
    this.divek = 0;
    this.divel = this.divel < 5 ? this.divel + 1 : 0;
    this.dvx = this.T.diver.pts[this.divel][0]; this.dvy = this.T.diver.pts[this.divel][1];
  };
  P.shoal_moves = function () {
    var K = this.K, k, q, x;
    this.shk += 1;
    k = this.shk;
    if (k > K.STAY) {
      this.shk = 0;
      this.shoal_t = K.SHOAL_NOT;
      return;
    }
    q = K.STAY - k;
    if (q > k) q = k;
    q = K.REACH - q;
    x = K.SHOAL_X;
    if (q > 0) x += (q * q * K.REACH_K) >> 8;
    this.shx = 160 * 64 + (this.shd ? x : -x);
    this.shy = K.SHOAL_Y + r14(this.SIN[((k * K.SWAY) & 0xFFFF) >> 6] * K.SWAY_R);
  };
  P.shoal_met = function () {
    var K = this.K, h = K.REACH >> 1, dy, dx;
    if (this.shk <= h || this.shk >= K.STAY - h) return 0;
    dy = (this.y >> 2) - this.shy;
    if (dy < 0) dy = -dy;
    if (dy >= 22 * 64) return 0;
    dx = (this.x >> 2) - this.shx;
    if (dx < 0) dx = -dx;
    return dx < K.SHOAL_W[dy >> 6] ? 1 : 0;
  };

  // ------------------------------------------------------ holds, paths --
  P.held_clip = function () { return this.state === ST_HOLD && this.hold !== H_SHUT ? 1 : 0; };
  P.loose = function (at, vx, vy) {
    this.x = at[0]; this.y = at[1];
    this.vx = vx;
    this.vy = vy;
    this.state = ST_PLAY;
    this.clip = H_NONE;
    this.hold = H_NONE;
    this.reg = 0;
    this.band = 0;
    this.fside = [0, 0, 0, 0, 0, 0, 0, 0];
    this.wet = this.depth(this.y);
  };
  P.hold_for = function (why, on) {
    this.state = ST_HOLD;
    this.hold = why;
    this.timer = this.K.HOLD[why];
    this.clip = why === H_SHUT ? H_NONE : why;
    this.clipon = on;
  };
  P.pause = function (why) { this.hold_for(why, this.y < 92160 ? 0 : 1); };
  P.carry = function (path) {
    this.path = path;
    this.leg = 0;
    this.state = ST_CARRY;
    this.clip = H_NONE;
    this.hold = H_NONE;
    this.aim();
  };
  P.aim = function () {
    var g = this.K.WAYS[this.path][this.leg];
    this.legn = g[0];
    this.tx = g[1];
    this.ty = g[2];
    if (this.path === P_FLAT && this.leg === 0) {
      this.tx = ((this.x >> 2) + 160 * 64) >> 1;
      if (this.y >> 2 > this.ty) this.ty = this.y >> 2;
    }
    this.dx = r14((this.tx - (this.x >> 2)) * g[3]);
    this.dy = r14((this.ty - (this.y >> 2)) * g[3]);
  };
  P.carried = function () {
    var K = this.K, T = this.T, d, p;
    this.legn -= 1;
    if (this.path === P_RIDE) {
      if (this.legn) {
        d = this.x + this.dx;
        if (d > 6144 && d < 75776) this.x = d;
        this.y += ((K.RIDE_Y << 2) - this.y) >> 4;
        return;
      }
      d = this.dx > 0 ? 1 : -1;
      this.loose(T.rides[d > 0 ? 1 : 0], -d * K.RIDE_VX, -K.RIDE_VY);
      return;
    }
    if (this.legn) {
      this.x += this.dx;
      this.y += this.dy;
      return;
    }
    this.x = this.tx << 2;
    this.y = this.ty << 2;
    this.leg += 1;
    if (this.leg < K.WAYS[this.path].length) {
      this.aim();
      return;
    }
    p = this.path;
    if (p === P_URCHIN) this.hold_for(H_SCOOP, 0);
    else if (p === P_CRAB) this.hold_for(H_HOOK, 0);
    else if (p === P_TOSSL || p === P_SPOUTL) this.loose([this.x, this.y], K.ROLL_V, 0);
    else if (p === P_TOSSR || p === P_SPOUTR) this.loose([this.x, this.y], -K.ROLL_V, 0);
    else if (p === P_HOLE) this.hold_for(H_GOLD, 1);
    else {
      this.clip = H_NONE;
      lose(this, FLAT);
    }
  };
  P.held = function () {
    this.timer -= 1;
    if (this.timer > 0) return;
    var K = this.K, T = this.T, why = this.hold, w, red;
    if (why === H_GONDOLA) {
      pts(this, this.pot * 25000);
      this.pot = 2;
      this.emit(EV.JACKPOT);
      this.loose(T.gondola_out, this.rnd(2) ? K.JACK_X : -K.JACK_X, K.JACK_Y);
    } else if (why === H_HANG || why === H_SUNSET) {
      w = this.wet;
      this.loose([this.x, this.y], this.vx, this.vy);
      this.wet = w;
    } else if (why === H_SPOUT) {
      this.y = 618 * 307;
      red = this.got >> 2 & 1;
      this.carry(red && (!(this.got >> 3 & 1) || this.spouts & 1) ? P_SPOUTL : P_SPOUTR);
    } else if (why === H_GOLD) {
      if (this.golds < MANY) this.golds += 1;
      pts(this, 3000 * this.golds);
      this.emit(EV.GOLD);
      this.loose(T.gold_out, -K.GOLD_X, -K.GOLD_Y);
    } else if (why === H_PEARL || why === H_SHUT) {
      this.loose(T.clam_out, K.CLAM_X + ((this.rnd(256) * K.CLAM_R) >> 8), -K.CLAM_Y);
      this.air = K.AIR;
      if (!won(this, CLAM)) {
        if (this.pearls < MANY) this.pearls += 1;
        pts(this, 3000 * this.pearls);
        this.emit(EV.PEARL);
      }
    } else if (why === H_SCOOP) {
      this.loose(T.pelican_out, K.SCOOP_X, -K.SCOOP_Y);
    } else {
      this.loose(T.boy_out, -K.HOOK_X, -K.HOOK_Y);
    }
  };
  P.serve = function (saved) {
    var K = this.K;
    this.loose(this.T.wait, 0, 0);
    this.state = ST_WAIT;
    this.charge = 0;
    this.air = K.AIR;
    this.nip = 0;
    this.saved = saved;
    this.lit = this.rnd(3);
    this.emit(EV.SERVE, saved);
  };
  P.waiting = function (keys) {
    var K = this.K;
    if (keys & (K_LEFT | K_RIGHT | K_PLUNGE)) {
      if (this.charge < K.PULL_MAX) this.charge += 1;
    } else if (this.charge) {
      this.loose(this.T.launch, K.LAUNCH_VX + ((this.charge * K.PULL_KX) >> 8), -(K.LAUNCH_VY + ((this.charge * K.PULL_KY) >> 8)));
      this.safe_t = this.saved ? 0 : K.SAFE_T;
      if (this.hang_t > this.safe_t) this.safe_t = this.hang_t;
      this.charge = 0;
      this.first = 1;
      this.emit(EV.LAUNCH);
    }
  };

  // ------------------------------------------------------------ waves ---
  P.swell = function (big) {
    var i = this.waves[0] === 0 ? 0 : this.waves[1] === 0 ? 1 : this.waves[0] > this.waves[1] ? 0 : 1;
    this.waves[i] = 1;
    this.wavef[i] = (big ? W_BIG : 0) | (this.side > 0 ? W_RIGHT : 0);
  };
  P.waves_move = function () {
    var K = this.K, i;
    for (i = 0; i < 2; i++) {
      if (this.waves[i]) {
        this.waves[i] += 1;
        if (this.waves[i] === K.COME) this.emit(EV.BREAKS, this.wavef[i] & W_BIG);
        else if (this.waves[i] > K.OVER) this.waves[i] = 0;
      }
    }
  };
  P.wave_meets = function () {
    var K = this.K, i, w, f, right, d, n, v;
    for (i = 0; i < 2; i++) {
      w = this.waves[i];
      f = this.wavef[i];
      if (w > K.COME && w <= K.COME + K.HERE && !(f & W_HIT)) {
        this.wavef[i] = f | W_HIT;
        right = f & W_RIGHT;
        if (!(f & W_BIG)) {
          this.vy = -K.TOSS_V;
          this.vx += right ? K.TOSS_X : -K.TOSS_X;
          pts(this, 200);
          this.emit(EV.WAVE, right ? 1 : 0);
          continue;
        }
        if (this.rides < MANY) this.rides += 1;
        pts(this, 10000 * this.rides * (this.sun_t ? 2 : 1));
        this.emit(EV.RIDE, right ? 1 : 0);
        d = right ? 236 * 64 - (this.x >> 2) : (this.x >> 2) - 84 * 64;
        if (d < K.RIDE_LEAST) d = K.RIDE_LEAST;
        n = (d * K.RIDE_K) >> 16;
        v = K.RIDE_V;
        if (n < K.RIDE_N) {
          n = K.RIDE_N;
          v = r14(d * K.RIDE_R);
        }
        this.path = P_RIDE;
        this.leg = 0;
        this.legn = n;
        this.dx = right ? v : -v;
        this.dy = 0;
        this.tx = this.ty = 0;
        this.state = ST_CARRY;
        return 1;
      }
    }
    return 0;
  };

  // ---------------------------------------------------------- the ball --
  P.hit_map = function () {
    var K = this.K, R = this.R, r = this.struck, b;
    this.struck = 0;
    if (r === R.PELICAN || r === R.BOY) {
      if (r === R.PELICAN) {
        if (this.vx < K.AWAY_V) this.vx = K.AWAY_V;
        b = B_PELICAN;
      } else {
        if (this.vx > -K.AWAY_V) this.vx = -K.AWAY_V;
        b = B_BOY;
      }
      if (this.vy < K.AWAY_DN) this.vy = K.AWAY_DN;
      if (this.bumped(b)) this.emit(b === B_PELICAN ? EV.PELICAN : EV.BOY);
    } else if (r === R.EYE) {
      this.vy -= K.K_EYE;
      if (this.bumped(B_EYE)) this.emit(EV.EYE);
    } else if (r === R.BOAT) {
      if (this.bumped(B_BOAT)) this.emit(EV.BOAT);
    } else {
      if (r === R.BOOML) {
        if (this.vx > -K.BOOM_V) this.vx = -K.BOOM_V;
      } else if (this.vx < K.BOOM_V) {
        this.vx = K.BOOM_V;
      }
      this.vy = K.BOOM_DN;
      if (this.bumped(B_BOOM)) this.emit(EV.BOOM, r === R.BOOML ? 0 : 1);
    }
  };
  P.bumped = function (b) {
    var fresh = !((this.bump0 | this.bump1 | this.bump2) & b);
    this.bump0 |= b;
    return fresh;
  };
  P.ball_step = function () {
    var K = this.K, T = this.T, R = this.R, y = this.y, was = this.wet, w, vx, vy, ax, ay, m, x0, y0, b, i, r, g, y6, n, d;
    // 1. over the sea, in it, or between
    w = y <= T.wet0 ? 0 : y < T.wet1 ? 1 : 2;
    if (w !== was) {
      this.wet = w;
      if (w === 2) {
        this.emit(EV.DIVE);
      } else if (was === 0) {
        this.emit(EV.SPLASH);
        if (this.vx > K.SPLASH_V || this.vx < -K.SPLASH_V) this.vx -= shr(this.vx, 3) + shr(this.vx, 4);
      } else if (was === 2) {
        this.emit(EV.SURFACE);
      }
    }
    if (w === 1 && (this.waves[0] | this.waves[1]) && this.wave_meets()) return;
    // 2. forces
    vx = this.vx;
    vy = this.vy;
    if (w === 0) {
      if (this.t & 3) this.force(0, K.G);
      else this.force(-part(vx, K.D_AIR), K.G - part(vy, K.D_AIR));
    } else if (w === 2) {
      this.force(-part(vx, K.D_SEA), -K.LIFT - part(vy, K.D_SEA));
    } else {
      ax = -part(vx, K.D_TOP);
      if (this.side > 0) {
        if (vx <= K.FLOW) ax += K.DRIFT;
      } else if (vx >= -K.FLOW) {
        ax -= K.DRIFT;
      }
      ay = K.G - (((y - T.wet0) * K.WET_K) >> 16);
      if (vy < K.BOB_V && vy > -K.BOB_V) ay -= part(vy, K.BOB);
      else ay -= part(vy, K.D_TOP);
      this.force(ax, ay);
    }
    m = this.clamp();
    // 3. move, and what the map has there
    if (m > K.SUB_V) {
      this.move(this.vx >> 1, this.vy >> 1, 1);
      if (this.struck) this.hit_map();
      this.move(this.vx - (this.vx >> 1), this.vy - (this.vy >> 1), 1);
    } else {
      this.move(this.vx, this.vy, 0);
    }
    if (this.struck) this.hit_map();
    // 4. the fins of the band the ball is in
    x0 = this.x;
    y0 = this.y;
    y = y0;
    b = 0;
    for (i = 0; i < 4; i++) if (y >= this.BAND[i][0] && y <= this.BAND[i][1]) b = i + 1;
    if (b !== this.band) {
      this.band = b;
      this.fside = [0, 0, 0, 0, 0, 0, 0, 0];
    }
    if (b) {
      for (n = 0; n < 2; n++) {
        i = BANDS[b - 1][n];
        if (this.fon >> i & 1 && !(i < 2 && this.dunk_n)) this.flipper_hit(i);
      }
    }
    // 5. what is round, and only there
    r = this.region(this.x, this.y);
    if (r >= R.BODY) {
      if (r === R.GONDOLA) {
        g = T.gondola;
        if (this.disc_hit(g.x, g.y, g.r, K.E_RUBBER, K.K_GONDOLA, 0) && this.bumped(B_GONDOLA)) this.emit(EV.GONDOLA);
      } else {
        g = T.moray;
        if (this.disc_hit(g.x, g.y, g.r, K.E_RUBBER, K.K_MORAY, 0) && this.bumped(B_MORAY)) this.emit(EV.MORAY);
      }
    }
    y6 = this.y >> 2;
    if (w === 0) {
      for (n = 0; n < 3; n++) {
        d = y6 - this.gy[n];
        if (d < 17 * 64 && d > -17 * 64) {
          d = (this.x >> 2) - this.gx[n];
          if (d < 17 * 64 && d > -17 * 64) this.gull_near(n);
        }
      }
    } else if (w === 2 && this.dive_t === 0) {
      d = y6 - this.dvy;
      if (d < 19 * 64 && d > -19 * 64) {
        if (this.disc_hit(this.dvx << 2, this.dvy << 2, T.diver.r, K.E_RUBBER, 0, 1)) {
          this.dive_t = K.DIVE_T;
          if (this.bumped(B_DIVER)) this.emit(EV.DIVER);
        }
      }
    }
    this.clamp();
    if (this.cell(0, this.x, this.y)) {
      this.x = x0;
      this.y = y0;
      this.reverts += 1;
      this.fside = [0, 0, 0, 0, 0, 0, 0, 0];
    }
    was = this.reg;
    this.reg = r;
    if (r !== was && r === R.CLAM) this.emit(EV.SHUT);
  };
  P.gull_near = function (n) {
    var K = this.K, x = this.gx[n] << 2, y = this.gy[n] << 2;
    if (this.th && n === this.thn) {
      if (this.th === TH_FLIES && this.disc_hit(x, y, this.T.thief_r, K.E_RUBBER, K.K_THIEF, 0) && this.bumped(B_THIEF)) this.emit(EV.CAUGHT, n);
    } else if (this.disc_hit(x, y, this.T.gull_r, K.E_RUBBER, K.K_GULL, 0) && this.bumped(B_GULL << n)) {
      this.emit(EV.GULL, n);
    }
  };

  // ------------------------------------------------------------ a step --
  P.step = function (keys) {
    var K = this.K, still, st, n;
    this.t += 1;
    this.ev = [];
    this.keys = keys;
    if (this.state === ST_OVER) {
      this.lastkeys = keys;
      return;
    }
    if (this.dunk_n) this.dunk_n -= 1;
    if (this.state === ST_PLAY && keys & ~this.lastkeys) this.pressed(keys & ~this.lastkeys);
    this.fins_move(keys);
    still = this.held_clip();
    if (!still && (this.waves[0] | this.waves[1])) this.waves_move();
    st = this.state;
    if (st === ST_PLAY) this.ball_step();
    else if (st === ST_CARRY) this.carried();
    else if (st === ST_HOLD) this.held();
    else this.waiting(keys);
    if ((this.t & 3) === 0) {
      this.lap = (this.lap + K.LAP) & 0xFFFF;
      n = this.beat;
      this.beat = n < 2 ? n + 1 : 0;
      this.gull_moves(n);
      if (this.t & 4) this.diver_moves();
      else if (this.shk && !still) this.shoal_moves();
      if (this.botx && !still) bottle_moves(this);
    }
    orules(this);
    if (!still) clocks(this);
    this.lastkeys = keys;
  };
  P.pressed = function (press) {
    var K = this.K, T = this.T, w = this.depth(this.y), k;
    if (press & K_PLUNGE && this.smack_t === 0) {
      if (w === 1 && this.x > T.dunk[0] && this.x < T.dunk[1]) {
        this.smack_t = K.SMACK_T;
        this.dunk_n = K.DUNK_N;
        this.fside[0] = this.fside[1] = 0;
        this.vy = K.DUNK_V;
        this.vx = r16((this.x - 40960) * K.DUNK_K);
        this.emit(EV.DUNK);
      } else {
        this.emit(EV.SMACK);
      }
    }
    k = press & (K_LEFT | K_RIGHT);
    if (w === 1 && this.push_t === 0 && (k === K_LEFT || k === K_RIGHT)) {
      if (k === K_LEFT) {
        if (this.x > 38400) {
          if (this.vx > -K.PUSH_V) this.vx = -K.PUSH_V;
          this.push_t = K.PUSH_T;
          this.emit(EV.PUSH, 0);
        }
      } else if (this.x < 43520) {
        if (this.vx < K.PUSH_V) this.vx = K.PUSH_V;
        this.push_t = K.PUSH_T;
        this.emit(EV.PUSH, 1);
      }
    }
  };
  P.snapshot = function () {
    var s = 0, i, S = this;
    for (i = 0; i < 8; i++) s |= (S.fside[i] + 1) << (2 * i);
    return [S.x, S.y, S.vx, S.vy, S.fx, S.fy, S.state, S.timer, S.hold, S.clip, S.clipon].concat(S.fp, [
      s, S.fdown, S.fon, S.band, S.reg, S.wet, S.charge, S.path, S.leg, S.legn, S.tx, S.ty, S.dx, S.dy,
      S.dunk_n, S.air, S.nip], S.waves, S.wavef, [
      S.bump0, S.bump1, S.bump2, S.beat, S.lap], S.gx, S.gy, [
      S.th, S.thn, S.thk, S.hx, S.hy, S.divek, S.divel, S.dvx, S.dvy, S.shk, S.shd, S.shx, S.shy, S.botx,
      S.dirt, S.dropx, S.dropy, S.dropv, S.seed, S.tenth, S.score, S.ball, S.got], S.blows, [
      S.gulls, S.sunlap, S.suns, S.rides, S.pearls, S.golds, S.spouts, S.whale, S.pot, S.top, S.fed, S.caught,
      S.extra, S.first, S.lit, S.saved, S.setn, S.side, S.safe_t, S.hang_t, S.sun_t, S.turn_t, S.push_t,
      S.smack_t, S.boat_t, S.dive_t, S.dirt_t, S.splat_t], S.toss_t, [
      S.set_t, S.shoal_t, S.thief_t, S.shoals, S.letters, S.botn]);
  };

  // ================================================================== rules ==
  function pts(S, n) {
    S.score += S.hang_t ? n * 5 : n;
    if (S.score > SCORE_MAX) S.score = SCORE_MAX;
  }
  function won(S, f) {
    var K = S.K;
    if (S.got >> f & 1) return 0;
    if (f < 3) {
      S.blows[f] += 1;
      if (S.blows[f] < NEED[f]) {
        pts(S, 1000);
        S.emit(EV.MORE, f);
        return 1;
      }
    }
    S.got |= 1 << f;
    S.fon |= 4 << f;
    pts(S, 25000);
    if (S.safe_t < K.FIN_SAFE) S.safe_t = K.FIN_SAFE;
    S.emit(EV.FIN, f);
    if (S.got === 63) {
      if (S.sun_t) {
        S.sun_t = 0;
        S.gulls = 0;
        S.emit(EV.SUNEND);
      }
      S.hang_t = S.safe_t = K.HANG_T;
      S.emit(EV.HANG);
      S.pause(H_HANG);
    }
    return 1;
  }
  function hang_over(S) {
    var i;
    S.got = 0;
    S.blows = [0, 0, 0];
    S.fon = 3;
    for (i = 2; i < 8; i++) {
      S.fp[i] = 0;
      S.fd[i] = 0;
      S.fside[i] = 0;
    }
    S.emit(EV.HANGEND);
  }
  function lose(S, how) {
    if (how === URCHIN && S.fed & 1) {
      S.fed &= ~1;
      S.emit(EV.SCOOP, 0);
      S.carry(P_URCHIN);
      return;
    }
    if (how === CRAB && S.fed & 2) {
      S.fed &= ~2;
      S.emit(EV.SCOOP, 1);
      S.carry(P_CRAB);
      return;
    }
    if (S.safe_t) {
      S.emit(EV.SAVED, how);
      S.serve(1);
      return;
    }
    S.emit(EV.LOST, how);
    if (S.extra) {
      S.extra = 0;
      S.emit(EV.BALL);
      S.serve(0);
      return;
    }
    S.ball += 1;
    if (S.ball > S.balls) {
      S.state = ST_OVER;
      S.clip = H_GAMEOVER;
      S.clipon = S.y < 92160 ? 0 : 1;
      S.emit(EV.GAMEOVER);
      return;
    }
    S.serve(0);
  }
  function light(S, n) {
    var K = S.K;
    if (S.hang_t || S.sun_t || S.gulls >> n & 1) return;
    S.gulls |= 1 << n;
    pts(S, 500);
    S.emit(EV.LIT, n);
    if (S.gulls !== 7) return;
    if (S.suns && !S.sunlap) {
      S.sunlap = 1;
      S.gulls = 0;
      S.emit(EV.AGAIN);
      return;
    }
    S.sunlap = 0;
    S.sun_t = K.SUN_T;
    if (S.safe_t < K.SAFE_T) S.safe_t = K.SAFE_T;
    if (S.suns < MANY) S.suns += 1;
    S.set_t = K.SUN_SET;
    S.setn = 1;
    pts(S, 10000);
    S.emit(EV.SUN);
    if (S.state === ST_PLAY) S.pause(H_SUNSET);
  }
  function gull(S, n) {
    var K = S.K;
    if (S.dirt === 0 && S.dropy === 0 && S.splat_t === 0 && S.dirt_t === 0 && (S.y >> 2) < S.gy[n] - 230 && S.rnd(10) < 3) {
      S.dirt = n + 1;
      S.dirt_t = K.DIRT_T;
    }
    pts(S, 100);
    if (S.first) {
      S.first = 0;
      if (n === S.lit) {
        pts(S, 5000);
        S.emit(EV.THROW);
      }
    }
    light(S, n);
  }
  function person(S, f, side) {
    var K = S.K;
    if (side >= 0 && S.state === ST_PLAY && S.toss_t[side] === 0 && S.got >> f & 1 && S.got >> (f + 2) & 1) {
      S.toss_t[side] = K.TOSS_T;
      pts(S, 1000);
      S.emit(EV.TOSS, side);
      S.carry(side ? P_TOSSR : P_TOSSL);
      return;
    }
    if (won(S, f)) return;
    pts(S, 500);
    if (f === BOAT && S.x > 60416 && S.state === ST_PLAY) S.carry(P_HOLE);
  }
  function orules(S) {
    var K = S.K, i = 0, e, code, arg;
    while (i < S.ev.length) {
      e = S.ev[i];
      i += 1;
      code = e >> 8;
      arg = e & 255;
      if (code === EV.FLIP) {
        S.top = arg === LEFT3 || arg === RIGHT3 ? 1 : 0;
      } else if (code === EV.GULL) {
        gull(S, arg);
      } else if (code === EV.GONDOLA) {
        if (S.hang_t && S.state === ST_PLAY) {
          S.x = S.T.gondola_in[0]; S.y = S.T.gondola_in[1];
          S.vx = S.vy = 0;
          S.emit(EV.ABOARD);
          S.hold_for(H_GONDOLA, 0);
        } else if (S.top) {
          S.top = 0;
          if (S.pot < MANY) S.pot += 1;
          pts(S, 5000);
          S.emit(EV.KNOCK);
        } else {
          pts(S, 500);
        }
      } else if (code === EV.PELICAN) {
        person(S, PELICAN, 0);
      } else if (code === EV.BOY) {
        person(S, BOY, 1);
      } else if (code === EV.DIVER) {
        person(S, DIVER, -1);
      } else if (code === EV.MORAY) {
        person(S, MORAY, -1);
      } else if (code === EV.BOAT) {
        if (S.boat_t === 0) {
          S.boat_t = K.BOAT_T;
          person(S, BOAT, -1);
        }
      } else if (code === EV.EYE) {
        S.whale += 1;
        S.air = K.AIR;
        if (S.whale < 2) {
          pts(S, 5000);
          S.emit(EV.STIR);
        } else {
          S.whale = 0;
          if (S.spouts < MANY) S.spouts += 1;
          pts(S, 25000 * S.spouts);
          S.emit(EV.SPOUT);
          if (S.state === ST_PLAY) {
            S.vx = S.vy = 0;
            S.hold_for(H_SPOUT, 1);
          }
        }
      } else if (code === EV.SHUT) {
        if (S.state === ST_PLAY) {
          S.x = S.T.clam_in[0]; S.y = S.T.clam_in[1];
          S.vx = S.vy = 0;
          S.hold_for(S.got >> CLAM & 1 ? H_PEARL : H_SHUT, 1);
        }
      } else if (code === EV.CAUGHT) {
        pts(S, 1000 * (20 - ((S.thk * K.FLY_PAY + 32768) >> 16)));
        S.hx = S.gx[arg];
        S.hy = S.gy[arg];
        S.th = TH_HOME;
        S.thk = 0;
        S.thief_t = K.THIEF_T;
        if (S.caught < MANY) S.caught += 1;
        if (S.caught === 3) {
          S.extra = 1;
          S.emit(EV.EXTRA);
        }
      }
    }
  }
  function bottle_moves(S) {
    var K = S.K;
    S.botx += S.side > 0 ? K.BOTTLE_V : -K.BOTTLE_V;
    if (S.botx < 56 * 64 || S.botx > 264 * 64) S.botx = 0;
  }
  function letter(S) {
    var n = S.letters;
    S.letters = n < 4 ? n + 1 : 0;
    S.botx = 0;
    pts(S, 3000);
    S.emit(EV.LETTER, n);
    if (n === 0) {
      S.fed = 3;
      S.emit(EV.FED, 3);
    } else if (n === 1) {
      S.swell(1);
      S.emit(EV.SWELL, 2);
    } else if (n === 2) {
      pts(S, 50000);
    } else if (n === 3) {
      if (S.hang_t === 0 && S.sun_t === 0) {
        S.gulls = 3;
        S.sunlap = 1;
        gull(S, 2);
      }
    } else {
      S.whale = 1;
      S.emit(EV.STIR);
    }
  }
  function clocks(S) {
    var K = S.K, T = S.T, w, d;
    if (S.dropy) {
      S.dropv += K.DROP_G;
      S.dropy += S.dropv;
      if (S.dropy > K.DROP_END) {
        S.dropy = 0;
        S.splat_t = K.SPLAT_T;
        S.emit(EV.SPLAT);
      }
    }
    if (S.state === ST_PLAY) {
      w = S.wet;
      if (w === 2) {
        if (S.y > T.breath) {
          S.air -= 1;
          if (S.air === 0) {
            S.emit(EV.FLAT);
            S.carry(P_FLAT);
            S.clip = H_FLAT;
            S.clipon = 1;
            return;
          }
        } else if (S.air < K.AIR) {
          S.air += K.AIR_IN;
        }
        if (S.shk && S.shoal_met()) {
          S.shk = 0;
          S.shoal_t = K.SHOAL_ATE;
          pts(S, 2000);
          if ((S.fed & 1) === 0) {
            S.fed |= 1;
            S.emit(EV.FED, 0);
          } else if ((S.fed & 2) === 0) {
            S.fed |= 2;
            S.emit(EV.FED, 1);
          } else {
            pts(S, 8000);
            S.emit(EV.FED, 2);
          }
        }
        if (S.splat_t && S.splat_t < K.SPLAT_WET && S.y > 116736) clean(S);
      } else if (S.air < K.AIR) {
        S.air += K.AIR_IN;
      }
      if (S.air > K.AIR) S.air = K.AIR;
      if (S.botx && S.y > 88781 && S.y < 97997) {
        d = (S.x >> 2) - S.botx;
        if (d < 960 && d > -960) {
          letter(S);
          if (S.state !== ST_PLAY) return;
        }
      }
      if (w === 1 && (S.x < T.edge[0] || S.x > T.edge[1])) {
        S.nip += 1;
        if (S.nip > K.NIP) {
          S.nip = 0;
          lose(S, S.x < T.edge[0] ? URCHIN : CRAB);
        }
      } else {
        S.nip = 0;
      }
    } else {
      S.nip = 0;
    }
    S.tenth -= 1;
    if (S.tenth === 0) {
      S.tenth = K.TENTH;
      tenth(S);
    }
  }
  function clean(S) {
    S.splat_t = 0;
    pts(S, 2500);
    S.emit(EV.CLEAN);
  }
  function tenth(S) {
    var K = S.K, i, n, d, wait;
    S.bump2 = S.bump1;
    S.bump1 = S.bump0;
    S.bump0 = 0;
    if (S.safe_t) S.safe_t -= 1;
    if (S.push_t) S.push_t -= 1;
    if (S.smack_t) S.smack_t -= 1;
    if (S.boat_t) S.boat_t -= 1;
    if (S.dive_t) S.dive_t -= 1;
    if (S.dirt_t) S.dirt_t -= 1;
    if (S.thief_t) S.thief_t -= 1;
    for (i = 0; i < 2; i++) if (S.toss_t[i]) S.toss_t[i] -= 1;
    wait = S.state === ST_WAIT;
    if (S.hang_t && !wait) {
      S.hang_t -= 1;
      if (S.hang_t === 0) hang_over(S);
    }
    if (S.sun_t && !wait) {
      S.sun_t -= 1;
      if (S.sun_t === 0) {
        S.gulls = 0;
        S.set_t = K.SUN_REST;
        S.setn = 0;
        S.emit(EV.SUNEND);
      }
    }
    if (S.turn_t) {
      S.turn_t -= 1;
      if (S.turn_t === 0) {
        if (S.botx === 0) {
          if (S.botn === 0) bottle(S);
          S.botn = S.botn + 1 < K.BOTTLE_EVERY ? S.botn + 1 : 0;
        }
        S.side = -S.side;
        S.emit(EV.TURN, S.side > 0 ? 1 : 0);
      }
    }
    if (S.set_t && !(wait && S.sun_t)) S.set_t -= 1;
    if (S.set_t === 0 && !wait) {
      if (S.sun_t && S.setn === 0) S.setn = 1;
      n = S.setn;
      S.swell(n === 2);
      S.emit(EV.SWELL, n);
      S.set_t = S.sun_t ? K.SET_T[0] : K.SET_T[n];
      if (n === 2) {
        S.turn_t = K.TURN_T;
      }
      S.setn = n < 2 ? n + 1 : 0;
    }
    if (S.dirt) {
      n = S.dirt - 1;
      d = S.gx[n] - 158 * 64;
      if (d < 26 * 64 && d > -26 * 64) {
        S.dirt = 0;
        S.dropx = S.gx[n];
        S.dropy = (mul16(S.gy[n]) << 2) + 2048;
        S.dropv = K.DROP_V;
        S.emit(EV.DROP, n);
      }
    }
    if (S.splat_t) {
      S.splat_t -= 1;
      if (S.splat_t && S.splat_t < K.SPLAT_WET) {
        for (i = 0; i < 2; i++) {
          if (S.wavef[i] & W_BIG && S.waves[i] > K.COME) {
            clean(S);
            break;
          }
        }
      }
    }
    if (S.th === TH_NONE && S.thief_t === 0 && S.state === ST_PLAY && S.hang_t === 0 && S.sun_t === 0) S.steal();
    if (S.shk === 0) {
      if (S.shoal_t) S.shoal_t -= 1;
      if (S.shoal_t === 0) {
        S.shd = S.shoals ? 0 : 1;
        S.shoals ^= 1;
        S.shoal_moves();
        S.emit(EV.SHOAL, S.shd);
      }
    }
  }
  function bottle(S) {
    S.botx = S.side > 0 ? 255 * 64 : 65 * 64;
    S.emit(EV.BOTTLE, S.side > 0 ? 1 : 0);
  }

  root.EIGHTWAYS = {OSim: OSim, orules: orules, won: won, lose: lose, light: light, letter: letter, EV: EV, EV_NAMES: EV_NAMES, CLIP_NAMES: CLIP_NAMES,
    ST_PLAY: ST_PLAY, ST_WAIT: ST_WAIT, ST_CARRY: ST_CARRY, ST_OVER: ST_OVER, ST_HOLD: ST_HOLD, H_SHUT: H_SHUT, P_RIDE: P_RIDE,
    K_LEFT: K_LEFT, K_RIGHT: K_RIGHT, K_PLUNGE: K_PLUNGE};
})(typeof module !== "undefined" && module.exports ? module.exports : this);
