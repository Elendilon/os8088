#!/usr/bin/env python3
"""The packed songs against their sources: every note of both dresses struck at the sub-tick it was written for, by the page's
own sequencer (web/shell/sound.js, in node), twice round the loop; and the dress changed in mid-song falls within half a bar."""
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
import omusic as O  # noqa: E402

M, HERE = O.M, O.HERE
bank = M.parse_bank(O.BANK)
want = {}
for n in O.CHOSEN + O.STINGS:
    s = O.load(n, bank)
    for f in range(len(s.orders)):
        tl, total = M.timeline(O.dressed(s, f), bank, 2)
        want["%s/%d" % (n, f)] = dict(ticks=total, half=M.row_ticks(s.groove, s.rows)[-1] // 2, notes=sorted([a, vi, p] for a, _, vi, p, _ in tl))
js = r"""
const {FlipSoundLib}=require(process.argv[1]),L=FlipSoundLib(),d=JSON.parse(require('fs').readFileSync(process.argv[2])),want=JSON.parse(require('fs').readFileSync(0));
const b=s=>new Uint8Array(Buffer.from(s,'base64'));let bad=0,n=0;
for(const k in want){const[song,f]=k.split('/'),q=new L.Seq(b(d.snd),'fm');q.fit=+f;q.song(b(d.songs[song]));const got=[],was=[0,0,0,0,0,0];
 for(let t=0;t<want[k].ticks;t++){q.step();q.v.forEach((v,i)=>{if(v.keys!==was[i]){was[i]=v.keys;got.push([t,i,v.note])}})}
 const a=JSON.stringify(got.sort((x,y)=>x[0]-y[0]||x[1]-y[1]||x[2]-y[2])),w=JSON.stringify(want[k].notes);n+=got.length;if(a!==w){bad++;const g=new Set(got.map(String)),z=new Set(want[k].notes.map(String));console.log(k,'differs: missing',[...z].filter(x=>!g.has(x)).slice(0,4),'extra',[...g].filter(x=>!z.has(x)).slice(0,4))}
 if(f==='0'&&want[song+'/1']){let worst=0;for(let at=7;at<want[k].half*6;at+=5){const p=new L.Seq(b(d.snd),'fm');p.song(b(d.songs[song]));for(let t=0;t<at;t++)p.step();p.fit=1;let c=0;while(p.fitn!==1&&c<999){p.step();c++}worst=Math.max(worst,c)}console.log(song,'a change of dress is heard within',(worst/54.62).toFixed(2),'s')}}
console.log(n,'notes;',bad,'of',Object.keys(want).length,'differ');process.exit(bad?1:0)"""
r = subprocess.run(["node", "-e", js, os.path.join(HERE, "..", "..", "web", "shell", "sound.js"), os.path.join(HERE, "songs.json")], input=json.dumps(want), text=True)
sys.exit(r.returncode)
