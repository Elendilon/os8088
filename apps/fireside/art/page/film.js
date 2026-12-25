// node film.js SCENE.json OUT.raw STEP_MS FROM_MS TO_MS: frames of 320x200 rgb (a card of apps/postcard: 320x240) as the page's player shows them; film.py makes sheets of them
const fs = require('fs'), { Player } = require('./player.js');
let last = null;
const cv = { getContext: () => ({ createImageData: (w, h) => ({ data: new Uint8ClampedArray(w * h * 4) }), putImageData(i) { last = i; } }) };
(async () => {
  const [src, out, step, from, to] = [process.argv[2], process.argv[3], +process.argv[4], +process.argv[5] || 0, +process.argv[6] || 1e9];
  const p = new Player(cv, (s) => log.push([p.t | 0, s])), log = []; await p.load(JSON.parse(fs.readFileSync(src)));
  let seed = +process.argv[7] || 1; p.rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  p.song = () => { const e = (Math.floor(p.t / 95000) + 1) * 95000; return () => p.t >= e; };      // (songs of 95 s)
  p.onscene = () => { p.loops = 1; };
  const f = fs.openSync(out, 'w'); let n = 0, next = from; const marks = [];
  while (p.t < to && !p.loops) {
    p.frame(14.27);
    if (p.t >= next) { next += step; const N = 320 * p.H, b = Buffer.alloc(N * 3); for (let i = 0, j = 0; i < N * 4; i += 4) { b[j++] = last.data[i]; b[j++] = last.data[i + 1]; b[j++] = last.data[i + 2]; } fs.writeSync(f, b); marks.push(Math.round(p.t / 100) / 10); n++; }
  }
  console.log(JSON.stringify({ n, h: p.H, end: p.t | 0, loops: p.loops || 0, sfx: log.length, marks }));
})();
