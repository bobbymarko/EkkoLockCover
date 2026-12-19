"""Ekko lock cover v2: a TPU flip-top cover, printed upside down (lid on the bed), no supports.

Built with build123d (https://github.com/gumyr/build123d) on top of the v1 cover from Fusion (LockCover.step):
- the inside (the fit over the lock) is exactly v1's
- solid outer shoulders: flat top out to |x| = X1 (17 mm), rounded over the ridge, then 45 degrees, so they print
  cleanly upside down
- lid 0.2 mm thicker (1.2 mm)
- a flip-up flap in the lid: 0.6 mm slits (0.5 mm and below fuse in TPU on a 0.6 mm nozzle), a hinge groove that
  leaves 0.5 mm, and a tab as wide as the flap so the slit runs straight round it
- a window under the tab (0.6 mm gap round it), opened through to the inside, so nothing has to bridge

Usage: python lockcover.py [X1=17] [R_RIDGE=8] [TAB_END=19] [R_LOW=4] [GAP=0.6]
Writes EkkoLockCover_v2_TPU.stl and EkkoLockCover_v2_TPU.step next to this file (as lid-up; flip it for printing).
"""
from pathlib import Path
import math, sys
from build123d import *

HERE = Path(__file__).resolve().parent

X1 = float(sys.argv[1]) if len(sys.argv) > 1 else 17.0
TOP, WALL = 29.0, 1.0
K_OUT = TOP + X1
K_IN = K_OUT - WALL * math.sqrt(2)

src = import_step(str(HERE / "LockCover.step"))
v1 = src.solids()[0] if hasattr(src, "solids") else src
bb = v1.bounding_box()

def cavity_of(part, zb):
    box = Pos(0, 0, (0.3 + zb) / 2) * Box(bb.size.X + 4, bb.size.Y + 4, zb - 0.3)
    air = box - part
    inner = [s for s in air.solids() if s.bounding_box().size.X < bb.size.X + 1]
    return max(inner, key=lambda s: s.volume)

cav = cavity_of(v1, 28.5)
LID_ADD = 0.2
env0 = v1 + cav           # capped at 28.5: the v1 slits (to 27.55) stay closed off
env = env0                           # the cover as if solid
ZS = 20.0  # extend the z=20 outline straight up, then the 45-degree cut shapes the shoulders
thin = env & (Pos(0, 0, ZS - 0.025) * Box(bb.size.X + 2, bb.size.Y + 2, 0.05))
tops = [f for f in thin.faces() if abs(f.center().Z - ZS) < 1e-3 and f.normal_at().Z > 0.99]
# Booleans with a prism extruded straight from this section face silently do nothing (OCC), so
# rebuild the outline as a polygon from sampled points and extrude that.
w = tops[0].outer_wire()
pts = [w.position_at(i / 400) for i in range(400)]
SMOOTH = False   # v6: a smooth spline outline, so the shoulder edges come out as single curves that can be filleted
with BuildPart() as pb:
    with BuildSketch(Plane.XY.offset(ZS)):
        if SMOOTH:
            with BuildLine():
                Spline(*[(p.X, p.Y) for p in pts[::4]] + [(pts[0].X, pts[0].Y)], periodic=False)
            make_face()
        else:
            Polygon(*[(p.X, p.Y) for p in pts], align=None)
    extrude(amount=TOP - ZS)
prism = pb.part
print("prism", round(prism.volume), "outside the old cover:", round((prism - env).volume))
env = env + prism

def halfspace(sgn, k):
    big = 200
    return Pos(sgn * k / 2, 0, k / 2) * Rot(0, sgn * 45, 0) * Pos(0, 0, big / 2) * Box(big, big, big)

# shoulders: intersect with a profile (XZ) that is flat to the ridge, rounds over it with radius R_RIDGE, then drops
# at 45 degrees (same plane as v5). Fillet on the solid fails, so the rounding is built into the profile.
R_RIDGE = float(sys.argv[2]) if len(sys.argv) > 2 else 8.0
d = R_RIDGE * math.tan(math.radians(22.5))
cx, cz = X1 - d, TOP - R_RIDGE                      # arc centre
prof = [(-60, -5), (60, -5), (K_OUT + 5 - 0, -5)]
right = []
# lower corner: where the 45-degree face meets the wing end (x = XW at y = 0, from the z = 20 outline), rounded with R_LOW
XW = 22.4
R_LOW = float(sys.argv[4]) if len(sys.argv) > 4 else 4.0
d2 = R_LOW * math.tan(math.radians(22.5)); zc = K_OUT - XW          # corner height
right.append((60, ZS)); right.append((XW, ZS)); right.append((XW, zc - d2))
c2x, c2z = XW - R_LOW, zc - d2                                     # arc centre
for i in range(1, 24):
    t = math.radians(45 * i / 24)                                  # from the vertical tangent round to the 45-degree one
    right.append((c2x + R_LOW * math.cos(t), c2z + R_LOW * math.sin(t)))
right.append((X1 + d / math.sqrt(2), TOP - d / math.sqrt(2)))
for i in range(1, 24):
    t = math.radians(45 - 45 * i / 24)            # from the 45-degree tangent point back to the top
    right.append((cx + R_RIDGE * math.sin(t), cz + R_RIDGE * math.cos(t)))
right.append((cx, TOP))
left = [(-x, z) for (x, z) in reversed(right)]
poly = [(60, -5)] + right + left + [(-60, -5)]
poly = [(-60, -5), (60, -5)] + right + left
with BuildPart() as pp:
    with BuildSketch(Plane.XZ):
        Polygon(*poly, align=None)
    extrude(amount=60, both=True)
profile = pp.part
print("profile vol", round(profile.volume))
env = env & profile
# thicker lid: lower the cavity ceiling (the lid underside, z=28) by LID_ADD
ceil = Pos(0, 0, 28 - LID_ADD / 2 + 0.25) * Box(bb.size.X + 4, bb.size.Y + 4, LID_ADD + 0.5)
cav = cav - ceil
shell = env - cav
shell = max(shell.solids(), key=lambda s: s.volume)

# ---- v4 flap work (same numbers as lockcover_v2/v4) ----
Z0, ZTOP = 27.55, 30.5
R_OUT, R_IN = 9.15, 8.55
A0 = math.degrees(math.asin(4.8 / 9.05)); A1 = 138.1
Y_OUT, Y_IN = 4.80, 4.20
X_END0, X_END1 = 11.35, 11.95
h = ZTOP - Z0
cuts = []
for sgn in (1, -1):
    pts = [(R_OUT * math.cos(math.radians(A0 + (A1 - A0) * i / 60)), sgn * R_OUT * math.sin(math.radians(A0 + (A1 - A0) * i / 60))) for i in range(61)]
    pts += [(R_IN * math.cos(math.radians(A1 - (A1 - A0) * i / 60)), sgn * R_IN * math.sin(math.radians(A1 - (A1 - A0) * i / 60))) for i in range(61)]
    with BuildPart() as sec:
        with BuildSketch(Plane.XY.offset(Z0)):
            Polygon(*pts, align=None)
        extrude(amount=h)
    cuts.append(sec.part)
    x0 = R_IN * math.cos(math.radians(A0)) - 0.3
    cuts.append(Pos((x0 + X_END1) / 2, sgn * (Y_OUT + Y_IN) / 2, Z0 + h / 2) * Box(X_END1 - x0, Y_OUT - Y_IN, h))
cuts.append(Pos((X_END0 + X_END1) / 2, 0, Z0 + h / 2) * Box(X_END1 - X_END0, 2 * Y_OUT, h))
hy = 9.05 * math.sin(math.radians(A1))
cuts.append(Pos(-6.73, 0, 28.0) * Box(0.8, 2 * hy + 0.4, 1.0))       # hinge groove, leaves 0.5 mm
TX0 = 9.8
TW = 2 * Y_IN - 0.02   # v9: tab as wide as the flap, so its side slits carry straight on (0.01 off: coplanar faces break OCC booleans)
TX1 = float(sys.argv[3]) if len(sys.argv) > 3 else 19.0
TZ0 = 28.0   # tongue 1.0 thick
WX0 = X_END0 + 0.05
# v5: the flat top now reaches the tongue, so the gaps around it print on the FIRST layer: 1.1 mm, not 0.5 (0.6 nozzle)
GAP = float(sys.argv[5]) if len(sys.argv) > 5 else (Y_OUT - Y_IN)      # v7: 1.1 -> 0.8 (0.5 fused on v4)
WZ0 = 21.5                                                  # v7: down through the 0.2-2.7 mm skin into the inside (was 25.6)
win = Pos((WX0 + TX1 + GAP) / 2, 0, (WZ0 + 29.2) / 2) * Box(TX1 + GAP - WX0, TW + 2 * GAP + 0.04, 29.2 - WZ0)
win = fillet(win.edges().filter_by(Axis.Z).group_by(Axis.X)[-1], radius=2.0 + GAP)   # v8: end follows the tab tip (r2) + gap
cuts.append(win)  # window under the tongue
for c in cuts:
    shell = shell - c
tongue = Pos((TX0 + TX1) / 2, 0, (TZ0 + TOP) / 2) * Box(TX1 - TX0, TW, TOP - TZ0)
tongue = fillet(tongue.edges().filter_by(Axis.Z).group_by(Axis.X)[-1], radius=2.0)
shell = shell + tongue
parts = sorted(shell.solids(), key=lambda s: -s.volume)
print("X1", X1, "v1", round(v1.volume), "-> v2", round(parts[0].volume), "| extra solids", [round(p.volume, 3) for p in parts[1:]])
v6 = parts[0]
b = v6.bounding_box(); print("bbox", [round(v, 2) for v in (b.min.X, b.min.Y, b.min.Z, b.max.X, b.max.Y, b.max.Z)])
export_stl(v6, str(HERE / "EkkoLockCover_v2_TPU.stl"), tolerance=0.02, angular_tolerance=0.1)
export_step(v6, str(HERE / "EkkoLockCover_v2_TPU.step"))
