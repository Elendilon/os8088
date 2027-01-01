"""One layout of ../play/layouts.json (TABLE says which), as table.py, prints.py and photo.py want it."""
import json, math, os
_h = os.path.dirname(os.path.abspath(__file__)); NAME = os.environ.get('TABLE', 'round')
_p = [q for q in (os.path.join(os.environ.get('STORM_WORK', _h), 't_' + NAME, 'layout.json'), os.path.join(_h, 'layouts.json'), os.path.join(_h, '..', 'play', 'layouts.json')) if os.path.exists(q)][0]
J = json.load(open(_p))[NAME]
t2 = lambda q: [tuple(p) for p in q]                                                          # noqa: E731
C = J['c']; OUTER = t2(J['outer'][0]); LANE = t2(J['lane']) if J['lane'] else None; DISPLAYS = t2(J['displays']); APRON = [t2(a) for a in J['apron']]; CARDS = [tuple(c) for c in J['cards']]
DECK = 26                                                                                     # how high a deck is
class part:
    """What stands on one level: the floor's, or (z = DECK) a deck's."""
    def __init__(s, J, z=0):
        s.z = z; s.GUIDES = [t2(g) for g in J['guides']]; s.DIVIDERS = [t2(d) for d in J['dividers']]; bp = {tuple(p) for b in J['bands'] for p in b}; s.POSTS = [tuple(p) for p in J['posts'] if tuple(p) not in bp]; s.BANDS = [t2(b) for b in J['bands']]
        s.BUMPERS = [((b[0], b[1]), b[2], 'cap%d.png' % b[3], tuple(b[4])) for b in J['bumpers']]; s.SLINGS = [t2(q) for q in J['slings']]
        s.BANKS = [(b['id'], tuple(b['a']), tuple(b['b']), b['word'], tuple(b['dir'])) for b in J['banks']]; s.STANDUPS = [tuple(q[:4]) for q in J['standups']]; s.HOLES = t2(J['holes']); s.SPINNERS = t2(J['spinners']); s.GI = t2(J['gi'])
        s.INSERTS = [(n, t2(p), tuple(c), 3.0) for n, p, c in J['inserts']]; s.FLIPPERS = J['flippers']; s.PIX = [(t, x, y - z * math.tan(math.radians(13)) / 1.2, big) for t, x, y, big in J['text']]
FLOOR = part(J); UP = part(J['up'], DECK) if J.get('up') else None; PARTS = [q for q in (FLOOR, UP) if q]; DECKS = [t2(q) for q in J.get('decks', [])]; RAILS = J.get('rails', [])
for _k, _v in vars(FLOOR).items():
    if _k != 'z': globals()[_k] = _v
def _disc(at, r, n=36): return [(at[0] + r * math.cos(2 * math.pi * k / n), at[1] + r * math.sin(2 * math.pi * k / n) / 1.2) for k in range(n)]
KEY = [([(x, y - q.z * math.tan(math.radians(13)) / 1.2) for x, y in p], 1) for q in PARTS for p in [i[1] for i in q.INSERTS] + [_disc(h, 10.5) for h in q.HOLES]]
W = (250, 244, 228, 255)
TEXT = [('SUPERCELL', C, 571, 16, W, 'race')]
PIX = [p for q in PARTS for p in q.PIX]
FIELDNAME = J['field'] if isinstance(J.get('field'), str) else 'f' + NAME if J.get('field') else dict(road='froad', county='fcounty').get(NAME, 'field')
HOUSE = J.get('house')                                                                        # its windows are lamps, on a table where it is a target
ROAD = J.get('road')                                                                          # where small things lie on it: x, line, size
