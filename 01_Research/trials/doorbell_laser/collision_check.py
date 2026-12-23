"""Clearance check for what is still to be fitted: brackets, supports, wires, lids and latch.

Run with plain Python 3. Lengths in mm. x: right (seen from the front), y: down from the box
top, z: back from the outer face of A. Boxes are (x0,x1, y0,y1, z0,z1).
Panel geometry comes from nova3.py. Sizes marked * are assumptions, so measure the real parts.
"""
from math import cos, sin, radians, hypot

LEG, WID = 20, 16        # * L bracket leg and width
BUZZ = 14                # * buzzer diameter (manual allowed up to 24)
CORNER_Y = (51, 199)
LOW_FRONT_RIGHT = 203    # 199 touches the LED strap by 1.5 mm; the D slot lets the screw sit at 194-204

def gap(a, b):
    d = [max(a[2*i] - b[2*i+1], b[2*i] - a[2*i+1]) for i in range(3)]
    return max(d) if max(d) <= 0 else hypot(*[max(v, 0) for v in d])

def bracket(right, rear, y):
    """Two thin plates in one corner, 4 mm thick to include the screw head."""
    xa = (277, 281) if right else (3, 7)
    xb = (281 - LEG, 281) if right else (3, 3 + LEG)
    za = (193 - LEG, 193) if rear else (3, 3 + LEG)
    zb = (189, 193) if rear else (3, 7)
    return [(*xa, y - WID/2, y + WID/2, *za), (*xb, y - WID/2, y + WID/2, *zb)]

parts = {
    'F': [(3, 281, 35.9, 39.1, 3, 45), (3, 281, 35.9, 39.1, 175, 193)],
    'E': [(3, 281, 109.9, 113.1, 3, 193)],
    'H': [(3, 281, 274.9, 278.1, 3, 193)],
    'servo': [(129, 153, 2, 25, 0, 30)],
    'D4 with plugs*': [(208, 231, 0, 30, 3, 21)],
    'D3 with plugs*': [(208, 219, 36, 66, 24, 46)],
    'screen': [(23.5, 216.5, 144.6, 255.4, 3, 24)],
    'rails R': [(50.4, 66.4, 124, 272, 20, 30), (176.6, 192.6, 124, 272, 20, 30)],
    'Pi*': [(75, 165, 160, 235, 24, 65)],
    'Pi USB-C plug*': [(80, 95, 125, 160, 35, 50)],
    'Pi USB-A plug*': [(165, 215, 160, 200, 40, 60)],
    'camera': [(236.5, 261.5, 129.5, 153.5, 3, 20)],
    'LED strap': [(230.5, 268.5, 169.5, 192.5, 3, 20)],
    'buzzer*': [(249 - BUZZ/2, 249 + BUZZ/2, 212 - BUZZ/2, 212 + BUZZ/2, 3, 15)],
    'key': [(242, 262, 235, 255, 3, 53)],
    'UNO': [(195, 249, 243, 262, 109, 184)],
    'breadboard': [(20, 185, 248, 262, 126, 181)],
    'tray': [(17, 263, 262, 272, 56, 186)],
    'corner brackets': [b for r in (0, 1) for k in (0, 1) for y in CORNER_Y
                        for b in bracket(r, k, LOW_FRONT_RIGHT if (r, k, y) == (1, 0, 199) else y)],
    'E bracket on A': [(134, 150, 113.1, 113.1 + LEG, 3, 7), (134, 150, 113.1, 117, 3, 3 + LEG)],
    'E bracket on B': [(134, 150, 113.1, 113.1 + LEG, 189, 193), (134, 150, 113.1, 117, 193 - LEG, 193)],
    'F block on A': [(112, 172, 39.1, 54, 3, 12)],
    'F block on B': [(112, 172, 39.1, 54, 184, 193)],
    'light path': [(137, 147, 48, 109, 93, 103)],
    'D6 light': [(136, 148, 113.2, 145, 95, 107)],
    'wire drop': [(251, 261, 40, 240, 180, 187)],
}
touch = {('E', 'E bracket on A'), ('E', 'E bracket on B'), ('F', 'F block on A'), ('F', 'F block on B'),
         ('F', 'D3 with plugs*'), ('screen', 'rails R'), ('rails R', 'Pi*'), ('screen', 'Pi*'),
         ('Pi*', 'Pi USB-C plug*'), ('Pi*', 'Pi USB-A plug*'), ('E', 'wire drop'), ('UNO', 'wire drop'),
         ('UNO', 'tray'), ('breadboard', 'tray')}
bad = 0
names = list(parts)
print('STATIC (closest 12 pairs and every overlap)')
rows = []
for i, a in enumerate(names):
    for b in names[i+1:]:
        if (a, b) in touch: continue
        rows.append((min(gap(p, q) for p in parts[a] for q in parts[b]), a, b))
rows.sort()
for g, a, b in rows:
    if g <= 0: bad += 1
for g, a, b in [r for r in rows if r[0] <= 0] + [r for r in rows if r[0] > 0][:12]:
    print(f"  {'HIT ' if g <= 0 else 'ok  '} {g:6.1f}  {a} / {b}")

def rot(pts, deg, pivot):
    c, s = cos(radians(deg)), sin(radians(deg))     # opens upward and toward the back
    return [(pivot[0] + (z-pivot[0])*c + (pivot[1]-y)*s, pivot[1] + (y-pivot[1])*c - (pivot[0]-z)*s) for z, y in pts]
def outline(z0, z1, y0, y1, n=40):
    return [(z0+(z1-z0)*i/n, y) for i in range(n+1) for y in (y0, y1)]
def inside(pts, x0, x1, boxes):
    m = 999
    for z, y in pts:
        for b in boxes:
            if b[1] < x0 or b[0] > x1: continue
            m = min(m, hypot(max(b[4]-z, z-b[5], 0), max(b[2]-y, y-b[3], 0)))
    return m
G = outline(38, 181, 33, 36); SENS = outline(78, 118, 36, 50); J = outline(0, 196, -3, 0)
print('MOVING')
for name, shape, x, pivot, top, obstacles in (
    ('G 0-95 deg', G, (12, 272), (181, 36), 95, ('servo', 'D4 with plugs*', 'corner brackets')),
    ('sensor under G 0-95', SENS, (128, 156), (181, 36), 95, ('F', 'F block on A', 'F block on B', 'servo')),
    ('J 0-105 deg', J, (0, 284), (196, 0), 105, ('servo', 'corner brackets'))):
    for o in obstacles:
        m = min(inside(rot(shape, d/2, pivot), *x, parts[o]) for d in range(2*top + 1))
        if m <= 0: bad += 1
        print(f"  {'HIT ' if m <= 0 else 'ok  '} {m:6.1f}  {name} / {o}")
def jinner(deg, y): return 196 + (-y) * sin(radians(deg-90)) / cos(radians(deg-90))
for jd in (80, 90, 105):
    m = min((jinner(jd, y) - z) for z, y in rot(G, 90, (181, 36)) if y < 0)
    print(f"  {'HIT ' if m <= 0 else 'ok  '} {m:6.1f}  G at 90 / J stopped at {jd}" + ('  (so open J fully before G)' if m <= 0 else ''))
def k(deg):
    c, s = cos(radians(deg)), sin(radians(deg))
    return [(136 + x*c - u*s, 14 - (x*s + u*c)) for x, u in
            [(x, u) for x in (-5, 0, 5) for u in range(-5, 28)] + [(x, u/2) for x in range(5, 22) for u in range(37, 55)]]
for deg in (0, 30, 60, 75):
    over = [p for p in k(deg) if 147 <= p[0] <= 179 and p[1] < 0]
    print(f"  K {deg:2d} deg: {'over the tongue, J held' if over else 'clear, J can open'}")
# ---- assembly moves, with A already fastened to C ---------------------------
print('ASSEMBLY (A is on C; the right side and the back are open)')
A = [(0, 284, 0, 282, 0, 3)]
parts['H load'] = parts['tray'] + parts['UNO'] + parts['breadboard'] + [(212, 226, 243, 256, 77, 109)]   # with USB plug*
parts['screen posts'] = [(15, 21, 259.6, 274.6, 10, 16), (223, 229, 259.6, 274.6, 10, 16)]
parts['camera ribbon, loose*'] = [(165, 262, 90, 150, 20, 70)]
parts['camera ribbon, taped down*'] = [(165, 262, 118, 150, 20, 45)]
parts['screws at A corners'] = [(8, 20, y - 3, y + 3, -6, 7) for y in CORNER_Y] + [(264, 276, y - 3, y + 3, -6, 7) for y in CORNER_Y]
parts['G on F'] = [(12, 272, 33, 36, 38, 181)]
front_r = [b for y, q in ((51, 51), (199, LOW_FRONT_RIGHT)) for b in bracket(1, 0, q)]
old_r = [b for y in CORNER_Y for b in bracket(1, 0, y)]
rear_r = [b for y in CORNER_Y for b in bracket(1, 1, y)]
rear_l = [b for y in CORNER_Y for b in bracket(0, 1, y)]
left = [b for y in CORNER_Y for b in bracket(0, 0, y)] + rear_l
pins = [(270 - 1, 270 + 1, y - 1, y + 1, -5, 7) for y in CORNER_Y]          # screws that point forward through A
onA = ['servo', 'D4 with plugs*', 'screen', 'rails R', 'Pi*', 'Pi USB-C plug*', 'Pi USB-A plug*', 'camera',
       'LED strap', 'buzzer*', 'key', 'screen posts', 'E bracket on A', 'F block on A']
def sweep(boxes, axis, start):
    """Union of positions along one axis; start is where the part comes from."""
    out = []
    for b in boxes:
        b = list(b)
        if start > 0: b[2*axis+1] += start
        else: b[2*axis] += start
        out.append(tuple(b))
    return out
def move(title, boxes, axis, start, others, rest=()):
    """rest: parts it is meant to sit on, reported but not counted."""
    global bad
    worst = sorted((min(gap(p, q) for p in sweep(boxes, axis, start) for q in obs), n) for n, obs in others)
    hits = [(g, n) for g, n in worst if g < 0 and n not in rest]
    g, n = [w for w in worst if w[1] not in rest][0]
    print(f"  {'HIT ' if hits else 'ok  '} {title}: " + (', '.join(f'{n} {g:.1f}' for g, n in hits) if hits else f'closest {n} {g:.1f}'))
    return bool(hits)
P_ = lambda *n: [(k, parts[k]) for k in n]
base = P_(*onA) + [('brackets on C', left)]
bad += move('1 slide F+G+D3 in from the right', parts['F'] + parts['G on F'] + parts['D3 with plugs*'], 0, 250, base, ('F block on A',))
move('2a slide E in, camera ribbon loose', parts['E'], 0, 250, base + P_('F', 'D3 with plugs*', 'camera ribbon, loose*'), ('E bracket on A',))
bad += move('2b slide E+D6 in, ribbon taped below', parts['E'] + parts['D6 light'], 0, 250, base + P_('F', 'D3 with plugs*', 'camera ribbon, taped down*'), ('E bracket on A',))
bad += move('3 slide H+tray+UNO in', parts['H'] + parts['H load'], 0, 250, base + P_('E', 'D6 light'))
inside_now = base + P_('F', 'D3 with plugs*', 'D6 light', 'H load', 'G on F')
move('4a push D on with forward screws already in it', old_r + rear_r + pins, 0, 60, inside_now + [('A panel', A)])
move('4b push D on, front brackets on A, lower one at 199', rear_r, 0, 60, inside_now + [('front right brackets', old_r)])
print(f"      lower front right bracket to LED strap: at 199 {min(gap(p, q) for p in bracket(1,0,199) for q in parts['LED strap']):.1f}, at 203 {min(gap(p, q) for p in bracket(1,0,203) for q in parts['LED strap']):.1f}")
bad += move('4c push D on, front brackets on A at 51 and 203', rear_r, 0, 60, inside_now + [('front right brackets', front_r), ('wire drop', parts['wire drop'])])
bad += move('5 push B on from behind', [(0, 284, 0, 282, 193, 196)] + parts['F block on B'] + parts['E bracket on B'], 2, 60,
            P_('F', 'E', 'D6 light', 'H load', 'wire drop', 'G on F') + [('brackets', left + rear_r)], ('F', 'E'))
bad += move('6 lower J onto the box', [(0, 284, -3, 0, 0, 196), (147, 179, -3, 0, -19, 0)], 1, -200, P_('servo', 'F', 'G on F'))
bad += move('7 push K onto the servo shaft', [(131, 141, -13, 19, -17, -14), (141, 157, -13, -4.5, -17, -14)], 2, -60, P_('servo', 'camera', 'screws at A corners'))
lim = 0
for leg in range(10, 41):
    if 3 + leg < 23.5: lim = leg
print(f'Bracket leg must be at most {lim} mm at the lower front left (screen edge at x 23.5)')
print(f'Buzzer may be up to {2*(281-LEG-249)} mm wide before it reaches the lower right bracket')
print('RESULT', 'FAIL' if bad else 'PASS', bad)
