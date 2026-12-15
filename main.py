#!/usr/bin/env python3
# The tilted board and drooping loaf contrast with the robot's proud pose, making its small triumph readable at a glance.
"""Loaf Achieved: a flour-dusted robot hoists its first lopsided sourdough.
Procedural, deterministic, stdlib only. Writes a 1024x1024 PNG."""
import math, os, random, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)

def clamp(v): return 0 if v < 0 else 255 if v > 255 else int(v)
def mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

def blend(x, y, col, a):
    if a <= 0 or x < 0 or y < 0 or x >= W or y >= H: return
    if a > 1: a = 1
    i = (y * W + x) * 3
    px[i]   = clamp(px[i]   * (1 - a) + col[0] * a)
    px[i+1] = clamp(px[i+1] * (1 - a) + col[1] * a)
    px[i+2] = clamp(px[i+2] * (1 - a) + col[2] * a)

def shape(x0, y0, x1, y1, sdf, col, shade=None):
    """Fill where sdf(x,y) < 0, with ~1.5px anti-aliased edge."""
    for y in range(max(0, int(y0)), min(H, int(y1) + 1)):
        for x in range(max(0, int(x0)), min(W, int(x1) + 1)):
            d = sdf(x + 0.5, y + 0.5)
            if d < 1.5:
                c = shade(x, y) if shade else col
                blend(x, y, c, min(1.0, (1.5 - d) / 3.0 + 0.5))

def ellipse(cx, cy, rx, ry, col, rot=0.0, shade=None):
    ca, sa = math.cos(rot), math.sin(rot)
    R = max(rx, ry) + 3
    def sdf(x, y):
        dx, dy = x - cx, y - cy
        u = (dx * ca + dy * sa) / rx
        v = (-dx * sa + dy * ca) / ry
        return (math.hypot(u, v) - 1.0) * min(rx, ry)
    shape(cx - R, cy - R, cx + R, cy + R, sdf, col, shade)

def circle(cx, cy, r, col, shade=None):
    ellipse(cx, cy, r, r, col, 0.0, shade)

def rrect(cx, cy, hw, hh, rad, col, rot=0.0, shade=None):
    ca, sa = math.cos(rot), math.sin(rot)
    R = math.hypot(hw, hh) + 3
    def sdf(x, y):
        dx, dy = x - cx, y - cy
        u = abs(dx * ca + dy * sa) - (hw - rad)
        v = abs(-dx * sa + dy * ca) - (hh - rad)
        return math.hypot(max(u, 0), max(v, 0)) + min(max(u, v), 0) - rad
    shape(cx - R, cy - R, cx + R, cy + R, sdf, col, shade)

def capsule(x1, y1, x2, y2, r, col, shade=None):
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy or 1
    def sdf(x, y):
        t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / L2))
        return math.hypot(x - (x1 + t * dx), y - (y1 + t * dy)) - r
    shape(min(x1, x2) - r - 3, min(y1, y2) - r - 3,
          max(x1, x2) + r + 3, max(y1, y2) + r + 3, sdf, col, shade)

def poly(pts, col, shade=None):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    n = len(pts)
    def sdf(x, y):
        inside = False; dmin = 1e9
        for i in range(n):
            ax, ay = pts[i]; bx, by = pts[(i + 1) % n]
            if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
                inside = not inside
            dx, dy = bx - ax, by - ay
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx*dx + dy*dy or 1)))
            dmin = min(dmin, math.hypot(x - (ax + t*dx), y - (ay + t*dy)))
        return -dmin if inside else dmin
    shape(min(xs) - 3, min(ys) - 3, max(xs) + 3, max(ys) + 3, sdf, col, shade)

def arc(cx, cy, r, a0, a1, width, col):
    steps = max(8, int(abs(a1 - a0) * r / 6))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev: capsule(prev[0], prev[1], p[0], p[1], width, col)
        prev = p

def vgrad(top, bot, y0, y1):
    return lambda x, y: mix(top, bot, max(0.0, min(1.0, (y - y0) / (y1 - y0))))

# ---------------- palette ----------------
CREAM=(255,243,220); WALL_T=(250,214,160); WALL_B=(238,164,110)
TEAL=(38,110,108); TEAL_D=(24,74,76); MINT=(168,216,196); MINT_D=(110,170,150)
CORAL=(224,84,66); CORAL_D=(188,58,48); SAGE=(122,168,120)
WOOD=(176,116,66); WOOD_D=(140,86,44); CRUST=(196,118,52); CRUST_D=(152,82,36)
CRUMB=(246,206,140); AMBER=(255,196,64); WHITE=(255,252,246); INK=(52,44,40)
PINK=(244,150,138); STEEL=(196,206,204)

rng = random.Random(20261214)

# ---------------- background: warm kitchen ----------------
for y in range(H):
    c = mix(WALL_T, WALL_B, y / H)
    # soft radial glow behind the hero
    for x in range(W):
        g = max(0.0, 1.0 - math.hypot(x - 512, y - 470) / 640.0)
        cc = mix(c, (255, 236, 196), g * 0.55)
        i = (y * W + x) * 3
        px[i], px[i+1], px[i+2] = clamp(cc[0]), clamp(cc[1]), clamp(cc[2])

# arched window, left
rrect(196, 300, 118, 190, 110, (255, 226, 170))
rrect(196, 300, 100, 172, 96, (255, 240, 200))
circle(150, 218, 42, (255, 205, 110))                      # sun
ellipse(232, 300, 62, 24, WHITE); ellipse(160, 356, 52, 20, WHITE)
capsule(196, 132, 196, 468, 7, WOOD_D); capsule(100, 300, 292, 300, 7, WOOD_D)
rrect(196, 486, 132, 14, 8, WOOD)
# little plant on sill
poly([(150,486),(182,486),(174,440),(158,440)], CORAL)
for a in (-0.9,-0.45,0,0.45,0.9):
    capsule(166, 442, 166 + 44*math.sin(a), 442 - 46*math.cos(a), 7, SAGE)

# shelf with jars, right
rrect(838, 252, 128, 13, 7, WOOD)
for jx, jc, jh in ((770,(240,180,90),64),(838,(170,205,190),80),(906,(238,150,120),56)):
    rrect(jx, 252 - jh/2 - 10, 30, jh/2, 10, jc)
    rrect(jx, 252 - jh - 16, 32, 9, 6, WOOD_D)
# hanging pan
capsule(862, 330, 862, 372, 6, INK)
circle(862, 424, 52, (90,96,100)); circle(862, 424, 40, (120,128,132))
ellipse(846, 408, 16, 10, (170,178,180), -0.6)

# bunting across the top
for i in range(9):
    bx = 70 + i * 112
    by = 58 + 34 * math.sin(i / 8 * math.pi)
    col = [CORAL, AMBER, TEAL, PINK][i % 4]
    poly([(bx-34,by),(bx+34,by),(bx,by+58)], col)

# counter
poly([(0,842),(1024,842),(1024,1024),(0,1024)], TEAL, vgrad(TEAL,(26,84,84),842,1024))
rrect(512, 846, 540, 16, 8, WOOD, shade=vgrad(WOOD, WOOD_D, 830, 862))
for gx in range(60, 1024, 130):
    capsule(gx, 852, gx + 60, 852, 3, WOOD_D)
ellipse(512, 948, 330, 46, (20,66,66))                    # soft shadow

# spilled flour sack, bottom left
poly([(96,946),(238,946),(222,806),(118,792)], (232,214,182), vgrad((240,224,196),(214,190,152),792,946))
poly([(118,792),(222,806),(210,846),(128,838)], (214,190,152))
ellipse(168, 806, 52, 18, WHITE)
ellipse(268, 950, 92, 24, WHITE)                          # spilled pile
ellipse(300, 938, 46, 16, WHITE)
circle(168, 886, 30, CORAL); ellipse(168, 886, 20, 13, CRUMB)   # wheat badge-ish
# rolling pin, bottom right
capsule(742, 946, 918, 918, 26, (222,178,124))
capsule(742, 946, 700, 954, 11, WOOD_D); capsule(918, 918, 962, 910, 11, WOOD_D)
ellipse(830, 924, 60, 10, (240,200,150), -0.16)

# ---------------- robot ----------------
# legs + feet (below apron)
capsule(452, 880, 446, 940, 24, MINT_D); capsule(572, 880, 580, 940, 24, MINT_D)
ellipse(438, 952, 52, 22, CORAL_D); ellipse(590, 952, 52, 22, CORAL_D)
ellipse(424, 944, 30, 12, CORAL);   ellipse(576, 944, 30, 12, CORAL)

# arms hoisting up (behind board, hands drawn later)
for sx, ex, hx in ((392, 302, 270), (632, 722, 754)):
    capsule(sx, 726, ex, 560, 30, MINT, vgrad(MINT, MINT_D, 560, 760))
    capsule(ex, 560, hx, 360, 27, MINT, vgrad(MINT, MINT_D, 360, 580))
    circle(ex, 560, 26, TEAL); circle(ex, 560, 10, AMBER)      # elbow joint
    circle(sx, 726, 32, TEAL)                                   # shoulder

# body: round belly
ellipse(512, 756, 168, 158, MINT, shade=vgrad((190,228,208), MINT_D, 610, 910))
ellipse(452, 682, 62, 40, (216,242,228), -0.5)                  # sheen
# apron (flour-dusted sage) over belly
poly([(408,668),(616,668),(648,896),(376,896)], SAGE, vgrad((142,186,138),(96,146,98),668,896))
rrect(512, 668, 108, 16, 10, (96,146,98))
capsule(430, 668, 462, 606, 13, SAGE); capsule(594, 668, 562, 606, 13, SAGE)  # straps
rrect(512, 824, 74, 46, 16, (104,154,106))                      # pocket
capsule(452, 792, 572, 792, 5, (84,130,88))
# neckerchief
poly([(452,612),(572,612),(512,676)], CORAL)
circle(512, 620, 17, CORAL_D)

# head
rrect(512, 500, 168, 138, 74, MINT, shade=vgrad((196,232,214), MINT_D, 362, 638))
circle(344, 506, 34, TEAL); circle(680, 506, 34, TEAL)          # ear knobs
circle(344, 506, 15, AMBER); circle(680, 506, 15, AMBER)
ellipse(430, 420, 70, 34, (224,246,234), -0.45)                 # head sheen
# face screen
rrect(512, 512, 132, 104, 56, TEAL_D, shade=vgrad((34,92,96),(18,58,64),408,616))
# glowing eye (left, wide with pride) + squinting eye (right, happy arc)
circle(456, 492, 46, (255,214,110))                             # glow halo
circle(456, 492, 30, AMBER)
circle(456, 492, 17, (255,230,150))
circle(446, 481, 7, WHITE)
arc(576, 502, 32, math.pi*1.08, math.pi*1.92, 12, AMBER)        # squint ^ ^
# proud little smile + cheeks
arc(512, 536, 40, math.pi*0.15, math.pi*0.85, 9, (255,220,150))
ellipse(402, 556, 26, 15, PINK); ellipse(622, 556, 26, 15, PINK)

# tilted chef hat, flour-dusted
for hx, hy, hr in ((368,392,40),(414,372,48),(458,392,38)):
    circle(hx, hy, hr, WHITE, shade=vgrad(WHITE,(228,222,208),324,432))
rrect(412, 420, 76, 22, 12, WHITE, rot=-0.14, shade=vgrad(WHITE,(224,216,200),398,442))

# ---------------- board + lopsided loaf (the punchline) ----------------
tilt = 0.10   # board tips toward the drooping side
rrect(512, 330, 300, 30, 26, WOOD, rot=tilt, shade=vgrad((196,138,82), WOOD_D, 298, 362))
capsule(262, 314, 762, 364, 4, WOOD_D)
# hands gripping the board edge
for hx, hy in ((270, 352), (754, 380)):
    circle(hx, hy, 34, MINT); circle(hx, hy, 34, MINT)
    for f in (-20, 0, 20):
        capsule(hx + f, hy - 4, hx + f, hy - 26, 10, MINT)

# loaf: high proud dome on the left, sagging droop sliding right
ellipse(512, 226, 252, 118, CRUST_D, rot=0.13)                  # crust shadow base
ellipse(492, 204, 238, 112, CRUST, rot=0.13,
        shade=vgrad((222,150,78),(178,104,46),98,318))
circle(356, 182, 104, CRUST, shade=vgrad((230,160,86),(190,114,52),78,288))  # tall left dome
ellipse(700, 280, 108, 66, CRUST, rot=0.5,
        shade=vgrad((214,140,70),(166,94,42),218,348))         # drooping right end
ellipse(748, 324, 44, 34, CRUST_D, rot=0.5)                     # sag tip over the edge
ellipse(420, 146, 110, 44, (240,182,104), -0.25)                # golden sheen
# scoring slashes (pale, opening like a grin)
for sx, sy, sr in ((330,154,0.5),(452,136,0.35),(574,154,0.2),(672,202,0.55)):
    ellipse(sx, sy, 52, 15, CRUMB, rot=sr)
    ellipse(sx, sy - 4, 40, 8, (252,228,178), rot=sr)
# a few crumbs escaping off the droop
for cx, cy, cr in ((806,362,10),(838,410,8),(790,428,6)):
    circle(cx, cy, cr, CRUMB)

# steam curls of fresh bread
for sx, ph in ((392,0.0),(512,1.4),(628,2.6)):
    prev = None
    for i in range(21):
        t = i / 20
        p = (sx + 26 * math.sin(ph + t * 5.2), 108 - t * 78)
        if prev: capsule(prev[0], prev[1], p[0], p[1], 7 - t * 3, WHITE)
        prev = p

# sparkles of triumph
def sparkle(cx, cy, r, col):
    poly([(cx,cy-r),(cx+r*0.22,cy-r*0.22),(cx+r,cy),(cx+r*0.22,cy+r*0.22),
          (cx,cy+r),(cx-r*0.22,cy+r*0.22),(cx-r,cy),(cx-r*0.22,cy-r*0.22)], col)
for sx, sy, sr in ((196,150,26),(836,132,30),(892,560,22),(140,620,20),(770,96,18)):
    sparkle(sx, sy, sr, AMBER)

# ---------------- flour: dusting, cloud, speckles ----------------
# soft flour cloud puffs around robot and loaf
for cx, cy, r in ((262,520,40),(762,540,44),(238,712,36),(786,720,38)):
    for k in range(4):
        a = rng.uniform(0, 6.283); d = rng.uniform(0, r * 0.55)
        ellipse(cx + d*math.cos(a), cy + d*math.sin(a)*0.6,
                rng.uniform(16, 32), rng.uniform(10, 18), (252,238,214))
# white dust patches on apron + face + hat
for cx, cy, rx, ry, cc in ((452,736,44,24,(196,216,190)),(566,812,50,26,(196,216,190)),
                            (470,874,56,18,(196,216,190)),(404,446,30,16,(220,238,228)),
                            (626,452,26,14,(220,238,228))):
    ellipse(cx, cy, rx, ry, cc)
# flour handprint on the apron
circle(574, 742, 16, WHITE)
for a in (-0.9,-0.45,0,0.45,0.9):
    capsule(574, 736, 574 + 24*math.sin(a), 736 - 26*math.cos(a), 6, WHITE)
# seeded speckles: on robot, loaf, and drifting in the air
for _ in range(300):
    zone = rng.random()
    if zone < 0.45:   x, y = rng.gauss(512, 190), rng.gauss(680, 200)   # robot/apron
    elif zone < 0.65: x, y = rng.gauss(512, 240), rng.gauss(208, 80)    # loaf
    else:             x, y = rng.uniform(40, 984), rng.uniform(60, 900) # air
    r = rng.uniform(1.0, 3.0)
    circle(x, y, r, WHITE)
# a proud dusting on the nose-less face screen edge
for _ in range(26):
    a = rng.uniform(0, 6.283)
    circle(512 + 128*math.cos(a), 512 + 100*math.sin(a), rng.uniform(1.5, 3.5), WHITE)

# ---------------- write PNG ----------------
def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

raw = bytearray()
for y in range(H):
    raw.append(0)
    raw += px[y * W * 3:(y + 1) * W * 3]
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))
out_dir = os.environ.get("OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
with open(os.path.join(out_dir, "entry.png"), "wb") as f:
    f.write(png)
print("wrote", os.path.join(out_dir, "entry.png"), len(png), "bytes")
