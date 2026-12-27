/* Replay otrace.py's traces in osim.js, every step's snapshot and events against osim.py's.
 *     node docs/plans/floppy-flipper/surf/model/otrace.js          exit 0 when all match */
"use strict";
var fs = require("fs"), path = require("path"), os = require("os");
var E = require("./osim.js").EIGHTWAYS;
var stem = path.join(__dirname, "eightways.table");
var table = JSON.parse(fs.readFileSync(stem + ".json", "utf8")), raw = fs.readFileSync(stem + ".bin");
table.data = {};
Object.keys(table.blobs).forEach(function (k) {
  table.data[k] = new Uint8Array(raw.buffer, raw.byteOffset + table.blobs[k][0], table.blobs[k][1]);
});
var tr = JSON.parse(fs.readFileSync(path.join(os.tmpdir(), "eightways-otrace.json"), "utf8"));
tr.traces.forEach(function (a) {
  var S = new E.OSim(table, a.K, tr.TAB, a.begun[0][1]), F = tr.fields.length, ne = 0, g = 1, t, i, snap;
  for (t = 0; t < a.keys.length; t++) {
    if (S.state === E.ST_OVER) {
      if (!a.begun[g] || a.begun[g][0] !== t) { console.log("MISMATCH at step " + (t + 1) + ": a game is over here and not in osim.py"); process.exit(1); }
      S.reset(a.begun[g][1]);
      g++;
    }
    S.step(a.keys[t]);
    snap = S.snapshot();
    if (snap.length !== F) { console.log("the snapshots are not alike: " + snap.length + " values, osim.py has " + F); process.exit(1); }
    for (i = 0; i < F; i++) {
      if (snap[i] !== a.snaps[t * F + i]) {
        console.log("MISMATCH at step " + (t + 1) + ", rate " + a.rate + ": " + tr.fields[i] + " is " + snap[i] + ", osim.py has " + a.snaps[t * F + i]);
        process.exit(1);
      }
    }
    if (JSON.stringify(S.ev) !== JSON.stringify(a.events[t])) {
      console.log("MISMATCH at step " + (t + 1) + ", rate " + a.rate + ": events " + JSON.stringify(S.ev) + ", osim.py has " + JSON.stringify(a.events[t]));
      process.exit(1);
    }
    ne += S.ev.length;
  }
  if (g !== a.begun.length) { console.log("MISMATCH: osim.py began " + a.begun.length + " games, osim.js " + g); process.exit(1); }
  console.log("osim.js reproduces osim.py at " + a.rate + " steps a second: " + a.keys.length + " steps, " +
    a.keys.length * F + " values and " + ne + " events identical");
});
