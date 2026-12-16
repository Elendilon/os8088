#!/usr/bin/env python3
"""gatevideo.py - the films of gateflight.py's recordings, at the guest's own clock
(a frame is shown for its cycles / 4,772,727 s) with its rate, range and the lock's state.

    python3 docs/plans/regulus-gate/gatevideo.py RUNS OUT   # RUNS holds vga, vga0, cga,
                                                            # cga0, herc (the *0 NOLOCK)
"""
import json, sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont
HZ = 4772727.0
F1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 20)
F2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 16)
class Run:
    def __init__(self, d, title):
        J = json.load(open(d + '/frames.json')); self.F = J['frames']; self.dims = J['dims']; self.d = d; self.title = title
        c0 = self.F[0]['cy']; self.t = [(f['cy'] - c0) / HZ for f in self.F]
        self.dur = self.t[-1]; self.i = 0; self.cache = (None, None)
    def at(self, t):
        while self.i + 1 < len(self.F) and self.t[self.i + 1] <= t:
            self.i += 1
        return self.i
    def img(self, i):
        if self.cache[0] != i:
            w, h = self.dims
            self.cache = (i, Image.frombytes('RGB', (w, h), open('%s/f%04d.raw' % (self.d, i), 'rb').read()).resize((640, 400), Image.NEAREST))
        return self.cache[1]
    def fps(self, i):
        a, b = max(0, i - 2), min(len(self.F) - 1, i + 3)
        return (b - a) / max(1e-6, self.t[b] - self.t[a])
    def state(self, i):
        f = self.F[i]
        if f['mode'] == 10: return 'IN THE LANE'
        if f['lz'] < 0: return 'ARRIVED: the far gate behind'
        lk = f.get('lock', 0)
        if lk & 2: return 'LANE LOCK: on the line, gate FLAT'
        if lk & 1: return 'LANE LOCK: turning onto the line'
        return 'free flight: mesh, approach lights'
def cell(r, t):
    i = r.at(min(t, r.dur))
    C = Image.new('RGB', (640, 470), (20, 20, 24))
    C.paste(r.img(i), (0, 70))
    d = ImageDraw.Draw(C)
    d.text((8, 6), r.title, fill=(255, 255, 255), font=F1)
    f = r.F[i]
    rng = ('range %.2f km' % (f['rng'] / 2000.0)) if f['mode'] != 10 else ''
    d.text((8, 36), '%4.1f fps   %s' % (r.fps(i), rng), fill=(240, 230, 110), font=F2)
    d.text((300, 36), r.state(i), fill=(120, 220, 255), font=F2)
    return C
def make(out, runs, fps=30, tail=0.5):
    W = 640 * len(runs)
    dur = max(r.dur for r in runs) + tail
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx470' % W, '-r', str(fps),
                          '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-vf', 'scale=iw*%d:ih*%d:flags=neighbor' % ((2, 2) if len(runs) == 1 else (1, 1)), out], stdin=subprocess.PIPE)
    n = int(dur * fps)
    for k in range(n):
        S = Image.new('RGB', (W, 470))
        for j, r in enumerate(runs):
            S.paste(cell(r, k / fps), (640 * j, 0))
        p.stdin.write(S.tobytes())
    p.stdin.close(); p.wait()
    print(out, '%.1f s' % dur, os.path.getsize(out) // 1024, 'KB')
B, O = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/'
make(O + 'gate-jump-prototype-vga.mp4', [Run(B + 'vga', 'PROTOTYPE on VGA - emulated XT, 4.77 MHz, real time')])
make(O + 'gate-jump-today-vs-prototype-vga.mp4', [Run(B + 'vga0', 'TODAY (VGA): mesh, flown straight in'), Run(B + 'vga', 'PROTOTYPE (VGA): lights, lock, flat gate')])
make(O + 'gate-jump-today-vs-prototype-cga.mp4', [Run(B + 'cga0', 'TODAY (CGA): mesh, flown straight in'), Run(B + 'cga', 'PROTOTYPE (CGA): lights, lock, flat gate')])
make(O + 'gate-jump-prototype-hercules.mp4', [Run(B + 'herc', 'PROTOTYPE on Hercules - emulated 5150, real time')])
