"""One layout of ../play/layouts.json (TABLE says which), as table.py, prints.py and photo.py want it."""
import json, math, os
_h = os.path.dirname(os.path.abspath(__file__)); NAME = os.environ.get('TABLE', 'round')
_p = [q for q in (os.path.join(_h, 'layouts.json'), os.path.join(_h, '..', 'play', 'layouts.json')) if os.path.exists(q)][0]
J = json.load(open(_p))[NAME]
t2 = lambda q: [tuple(p) for p in q]                                                          # noqa: E731
C = J['c']; OUTER = t2(J['outer'][0]); LANE = t2(J['lane']) if J['lane'] else None; GUIDES = [t2(g) for g in J['guides']]; DIVIDERS = [t2(d) for d in J['dividers']]
BANDPOSTS = {tuple(p) for b in J['bands'] for p in b}; POSTS = [tuple(p) for p in J['posts'] if tuple(p) not in BANDPOSTS]; BANDS = [t2(b) for b in J['bands']]
BUMPERS = [((b[0], b[1]), b[2], 'cap%d.png' % b[3], tuple(b[4])) for b in J['bumpers']]; SLINGS = [t2(s) for s in J['slings']]
BANKS = [(b['id'], tuple(b['a']), tuple(b['b']), b['word'], tuple(b['dir'])) for b in J['banks']]; STANDUPS = [(s[0], s[1], s[2], s[3]) for s in J['standups']]
HOLES = t2(J['holes']); SPINNERS = t2(J['spinners']); DISPLAYS = t2(J['displays']); APRON = [t2(a) for a in J['apron']]; CARDS = [tuple(c) for c in J['cards']]; GI = t2(J['gi'])
INSERTS = [(n, t2(p), tuple(c), 3.0) for n, p, c in J['inserts']]
FLIPPERS = J['flippers']
def _disc(at, r, n=36): return [(at[0] + r * math.cos(2 * math.pi * k / n), at[1] + r * math.sin(2 * math.pi * k / n) / 1.2) for k in range(n)]
KEY = [(p, 1) for _, p, _, _ in INSERTS] + [(_disc(h, 10.5), 1) for h in HOLES]
W = (250, 244, 228, 255)
TEXT = [('SUPERCELL', C, 571, 16, W, 'race')]
PIX = [(s, x, y, big) for s, x, y, big in J['text']]
FIELDNAME = dict(road='froad', county='fcounty').get(NAME, 'field')
HOUSE = J.get('house')                                                                        # its windows are lamps, on a table where it is a target
ROAD = J.get('road')                                                                          # where small things lie on it: x, line, size
