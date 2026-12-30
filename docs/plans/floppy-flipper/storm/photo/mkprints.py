import os
tp = os.environ.get('STORM_WORK', '/tmp') + '/t_' + os.environ['TABLE'] + '/'; os.makedirs(tp, exist_ok=True)
import scene, prints, layout, numpy as np
from PIL import Image
fr = scene.load(0); a = Image.fromarray((scene.art('dusk', fr) * 255).astype(np.uint8))
prints.cap('cap0', (196, 34, 30), (250, 238, 210), ''); prints.cap('cap1', (24, 74, 170), (244, 240, 226), ''); prints.cap('cap2', (240, 168, 28), (250, 240, 214), '')
prints.sling('sling0', a, False); prints.sling('sling1', a, True)
for c, h in (('S', (176, 26, 26)),): prints.face('f_blank', ' ', h)
prints.face('f_gold', ' ', (208, 140, 24)); prints.face('f_blue', ' ', (28, 84, 170))
prints.card('card0', [('SUPERCELL', 46, (150, 30, 26)), ('FEED THE STORM. SHOOT THE INFLOW.', 20, (20, 20, 40)), ('LIGHT RAIN. LIGHT LIGHTNING.', 20, (20, 20, 40))])
prints.card('card1', [('3 BALLS A GAME', 40, (150, 30, 26)), ('S-H-E-A-R LIGHTS LIGHTNING', 20, (20, 20, 40)), ('C-A-P-E LIGHTS RAIN', 20, (20, 20, 40))])
prints.ink(dict(key=layout.KEY, text=layout.TEXT, line=[])).save(tp + 'ink.png')
