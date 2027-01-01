import os
tp = os.environ.get('STORM_WORK', '/tmp') + '/t_' + os.environ['TABLE'] + '/'; os.makedirs(tp, exist_ok=True)
import scene, prints, layout, numpy as np
from PIL import Image
fr = scene.load(0); a = Image.fromarray((scene.art('dusk', fr) * 255).astype(np.uint8))
prints.cap('cap0', (196, 34, 30), (250, 238, 210), ''); prints.cap('cap1', (24, 74, 170), (244, 240, 226), ''); prints.cap('cap2', (240, 168, 28), (250, 240, 214), '')
prints.sling('sling0', a, False); prints.sling('sling1', a, True)
for c, h in (('S', (176, 26, 26)),): prints.face('f_blank', ' ', h)
prints.face('f_gold', ' ', (208, 140, 24)); prints.face('f_blue', ' ', (28, 84, 170))
L1, L2, L3, L4 = ('ON THE ROAD A FLIPPER CHANGES RUT.', 'DROP E-Y-E AND SHOOT THE LANE.', 'ALL FIVE JOBS LIGHT INTERCEPT', 'CHASERS X3 LIGHT LIGHTNING') if layout.NAME == 'county' else layout.J['cards2'] if layout.J.get('cards2') else ('FEED THE STORM. SHOOT THE INFLOW.', 'LIGHT RAIN. LIGHT LIGHTNING.', 'S-H-E-A-R LIGHTS LIGHTNING', 'C-A-P-E LIGHTS RAIN')
prints.card('card0', [('SUPERCELL', 46, (150, 30, 26)), (L1, 20, (20, 20, 40)), (L2, 20, (20, 20, 40))])
prints.card('card1', [('3 BALLS A GAME', 40, (150, 30, 26)), (L3, 20, (20, 20, 40)), (L4, 20, (20, 20, 40))])
prints.ink(dict(key=layout.KEY, text=layout.TEXT, line=[])).save(tp + 'ink.png')
