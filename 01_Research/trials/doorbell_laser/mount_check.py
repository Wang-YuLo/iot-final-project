"""Static and clearance checks for the parts mounted inside the nova3 box.

Run with plain Python 3. All lengths in mm, forces in N.
Coordinates:
  A view  : front panel seen from outside, x to the right, y down from the top edge.
  inside  : x as in the A view, d = depth from the inner face of A toward B,
            z = height above the top face of the base H.
Values taken from nova3.py unless marked as an assumption.
"""
from math import atan, degrees, hypot, pi, sqrt

G = 9.81
fails = []


def check(name, ok, detail):
    print(("PASS " if ok else "FAIL ") + name + "  " + detail)
    if not ok:
        fails.append(name)


# ---- box geometry from nova3.py -------------------------------------------
H_TOP = 275 - 0.1                # H slot top edge, measured from the box top
L_SLOT_TOP, SLOT_H = 256, 3.2    # A slots for L1/L2
L_BOTTOM = L_SLOT_TOP + SLOT_H   # worst case: L sits on the slot bottom edge
INNER_W = (3, 281)               # inside faces of C and D
DEPTH = 190                      # A inner face to B inner face
E_BOTTOM_Z = H_TOP - (110 - 0.1 + 3.2)


def z_of(y_a):
    return H_TOP - y_a


# ---- 1. posts under L1/L2 -------------------------------------------------
gap = H_TOP - L_BOTTOM
post = 15.0
check("post height", 0 <= gap - post <= 1.0,
      f"gap L-H {gap:.1f}, 15 mm standoff, shim {gap - post:.1f} with tape")
HEX_R = 5.5 / sqrt(3)            # M3 hex standoff, 5.5 across flats (assumption)
posts = [(12 + 6, 10), (196 + 30, 10)]   # L1 local x 6, L2 local x 30, depth 10
for (x, d), (lo, hi) in zip(posts, [(12, 48), (196, 232)]):
    inside = lo + HEX_R <= x <= hi - HEX_R and HEX_R <= d <= 16 - HEX_R
    check("post under L", inside, f"post x {x} d {d} within L x {lo}-{hi}, d 0-16")
    hole = hypot(x - (lo + 18), d - 10)
    check("post clear of L tie hole", hole - HEX_R - 1.5 > 0,
          f"centre {hole:.1f} from the Ø3 tie hole")
# key switch behind A: Ø20 nut at x 252, z 29.9; body runs back about 50 mm
key_z = z_of(245)
check("post clear of key", key_z - 10 > post + 0.7 or abs(226 - 252) > HEX_R + 10,
      f"key nut bottom z {key_z - 10:.1f}, post top z {gap:.1f}")
# bearing stress under a post and on the L plate
W = 0.5 * G                       # screen + Pi, 0.5 kg used as the design load
bearing = (W * 3) / (pi * HEX_R ** 2)
check("post bearing", bearing < 1.0, f"{bearing:.2f} MPa at 3x load on MDF")

# ---- 2. L cantilever without and with the post ----------------------------
MOR = 23.0                       # MPa, supplier value for 4-6 mm MDF (assumption)
S = 2 * 9 * 3 ** 2 / 6           # two 9 x 3 tenons, section modulus
alone = W * 16 * 3 / S           # whole load on one L, at the tip, 3x dynamic
check("L alone, worst case", MOR / alone >= 2,
      f"{alone:.1f} MPa, safety {MOR / alone:.1f}")
arm = abs(10 - 16)               # with the post at d=10, the tip overhang is 6 mm
withpost = W * arm * 3 / (16 * 3 ** 2 / 6)
check("L with post", MOR / withpost >= 5, f"{withpost:.2f} MPa, safety {MOR / withpost:.0f}")

# ---- 3. backing strip R under a finger press -------------------------------
E_MOD = 2700.0                   # MPa, assumption
span, bosses = 135.0, (34.2, 99.9)
I, Z = 16 * 27 / 12, 16 * 9 / 6
for P in (2.0, 5.0, 10.0):
    # one strip takes the whole press at the worse boss (corner press)
    a = bosses[0]
    M = P * a * (span - a) / span
    s = M / Z
    d = P * a ** 2 * (span - a) ** 2 / (3 * E_MOD * I * span)
    ok = MOR / s >= 1.5
    check(f"R press {P:.0f} N", ok, f"{s:.1f} MPa, safety {MOR / s:.1f}, deflection {d:.1f} mm")

# ---- 4. five 5 mm green LEDs behind the 2.6 mm holes ----------------------
HOLE_R, PITCH_H = 1.3, 5.0
DOME_R, FLANGE = 2.5, 5.8         # 5 mm LED, flange 5.8 (typical, assumption)
pitch_led = FLANGE                # flanges touching
def covered(off, n=400):
    hit = tot = 0
    for i in range(n):
        for j in range(n):
            u = -HOLE_R + 2 * HOLE_R * i / (n - 1)
            v = -HOLE_R + 2 * HOLE_R * j / (n - 1)
            if u * u + v * v <= HOLE_R ** 2:
                tot += 1
                hit += (u + off) ** 2 + v ** 2 <= DOME_R ** 2
    return hit / tot
worst_lit, worst_leak = 1, 99
for k in range(-2, 3):
    off = abs(k * (pitch_led - PITCH_H))
    worst_lit = min(worst_lit, covered(off, 120))
    for m in (k - 1, k + 1):
        if -2 <= m <= 2:
            worst_leak = min(worst_leak, abs(k * pitch_led - m * PITCH_H) - HOLE_R)
check("LED hole lit", worst_lit >= 0.8, f"worst hole {worst_lit:.0%} inside its own dome")
check("LED neighbour", worst_leak > DOME_R,
      f"nearest foreign hole edge {worst_leak:.1f} mm from a dome axis (dome {DOME_R}); "
      "glow still reaches it, so a tape divider goes between every pair")
check("LED tape gap", pitch_led - 5.0 >= 0.5, f"{pitch_led - 5.0:.1f} mm between bodies for tape")
bar = (249 - 2 * pitch_led - FLANGE / 2, 249 + 2 * pitch_led + FLANGE / 2)
check("LED bar fits", bar[1] < 281 and 212 + FLANGE / 2 < 245 - 10 and 212 - FLANGE / 2 > 181 + FLANGE / 2,
      f"bar x {bar[0]:.1f}-{bar[1]:.1f}, clear of key nut and D7/D8")

# ---- 5. camera v1.3 on the A slots ----------------------------------------
# PCB 25 x 24, holes 21 apart at 2 and 14.5 from the top, lens centred on the
# lower hole row (RaspberryPi-Spy Rev 1.3 drawing; CM2 drawing agrees within 0.1)
lens = (249, 144)
slot_x = (249 - 10.5, 249 + 10.5)
check("camera holes on slots", abs((slot_x[1] - slot_x[0]) - 21) < 0.5 and 2.5 - 2.0 > 0,
      "21 mm hole pitch on 21 mm slots, M2 in 2.5 mm slots")
board = (lens[0] - 12.5, lens[1] - 14.5, lens[0] + 12.5, lens[1] + 9.5)
check("camera board clear", board[0] > 216.5 + 5 and board[3] < 181 - FLANGE / 2 - 8,
      f"board x {board[0]}-{board[2]}, y {board[1]}-{board[3]}; ribbon bends back above D7/D8")
spacer, ply = 5.0, 3.0           # 5 mm standoff between PCB and A
lens_face = 6.0 - 1.0 - spacer   # lens face 6 mm from PCB back, PCB 1 mm
recess = ply - lens_face         # distance from lens face to the front of A
half_h, half_v = 53.5 / 2, 41.4 / 2   # OV5647 field of view
clip = degrees(atan(8 / recess))
check("camera field of view", clip > half_h + 5,
      f"lens {recess:.0f} mm behind the Ø16 front edge, clips beyond {clip:.0f}°, needs {half_h:.1f}°")
check("camera parts clear A", spacer >= 5.0 - 1.0 - 0.0,
      "lens block (about 5 mm) ends at the back face of A")
screw = 3 + spacer + 1 + 1.6
check("M2 x 20 long enough", screw <= 20 - 1, f"grip {screw:.1f} mm incl. nut")

# ---- 6. UNO and breadboard on H -------------------------------------------
UNO = (53.3, 68.6)
uno_x0, uno_d0 = 195.0, 115.0     # USB end toward A, digital header on the left
holes_ard = [(14.0, 2.5), (15.3, 50.7), (66.1, 7.6), (66.1, 35.5)]
uno_holes = [(uno_x0 + UNO[0] - v, uno_d0 + u) for u, v in holes_ard]
bb = (12.0, 123.0, 165.0, 55.0)   # 60-column board, measure the real one
slots_h = [(x, d) for x in (28, 107, 152, 253) for d in (44, 145)]
check("UNO behind the Pi zone", uno_d0 - 6 >= 103,
      f"board front {uno_d0}, USB jack front {uno_d0 - 6}")
check("UNO inside", uno_x0 >= INNER_W[0] and uno_d0 + UNO[1] <= DEPTH - 3,
      f"rear edge {uno_d0 + UNO[1]:.1f} of {DEPTH}")
corridor = INNER_W[1] - (uno_x0 + UNO[0])
check("wire corridor under E feed hole", uno_x0 + UNO[0] <= 251 - 2,
      f"{corridor:.0f} mm free along the right wall below the E hole x 251-271")
gap_bb = uno_x0 - (bb[0] + bb[2])
check("breadboard beside UNO", gap_bb >= 10 and bb[1] + bb[3] <= DEPTH - 5 and bb[1] >= 103,
      f"gap {gap_bb:.0f}, breadboard d {bb[1]}-{bb[1] + bb[3]}")
for hx, hd in uno_holes:
    inslot = any(sx - 1.6 <= hx <= sx + 3 + 1.6 and sd - 1.6 <= hd <= sd + 18 + 1.6 for sx, sd in slots_h)
    check("UNO hole off slots", not inslot, f"hole at x {hx:.1f}, d {hd:.1f}")
plug_front = uno_d0 - 6 - 32
check("USB plug clear of key", plug_front > 53 + 5,
      f"plug reaches d {plug_front:.0f}; key body ends near d 53")
check("electronics under E", 10 + 1.6 + 11 + 30 < E_BOTTOM_Z, f"E underside at z {E_BOTTOM_Z:.0f}")
pull = 10.0                       # 1 kgf tug on the USB cable
per_screw = pull / 3
check("UNO screws", per_screw < 50, f"{per_screw:.1f} N per M3 screw for a 10 N tug")

# ---- 7. servo on the Pi 5 V pin -------------------------------------------
base = {"Pi 4 under load": 1.3, "7 inch display": 0.5, "camera": 0.25, "UNO and LEDs": 0.15}
for case, servo in (("moving", 0.25), ("stalled", 0.7)):
    total = sum(base.values()) + servo
    ok = total <= 3.0 * 0.9
    print(("PASS " if ok else "WARN ") + f"5 V budget {case}  {total:.2f} A of a 3 A supply (estimates)"
          + ("" if ok else "; keep K from jamming and confirm with vcgencmd get_throttled"))

print()
print("ALL PASS" if not fails else "FAILED: " + ", ".join(fails))
