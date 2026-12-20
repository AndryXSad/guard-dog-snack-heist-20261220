import os, sys, math, zlib, struct

SS = 2
W = H = 1024
buf = bytearray(W * SS * H * SS * 3)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

INK = C("3a2418")

def px(x, y, col):
    x = int(x); y = int(y)
    if 0 <= x < W * SS and 0 <= y < H * SS:
        i = (y * W * SS + x) * 3
        buf[i:i+3] = bytes(col)

def span(y, x0, x1, col):
    y = int(y)
    if y < 0 or y >= H * SS:
        return
    x0 = max(0, int(x0)); x1 = min(W * SS - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W * SS + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)

def ellipse(cx, cy, rx, ry, col, ow=0, rot=0.0):
    if ow:
        ellipse(cx, cy, rx + ow, ry + ow, INK, 0, rot)
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    cr, sr = math.cos(rot), math.sin(rot)
    ext = math.sqrt((rx * cr) ** 2 + (ry * sr) ** 2) + 2
    exty = math.sqrt((rx * sr) ** 2 + (ry * cr) ** 2) + 2
    for y in range(int(cy - exty), int(cy + exty) + 1):
        dy = y - cy
        # solve for x range of rotated ellipse on this scanline
        a = (cr / rx) ** 2 + (sr / ry) ** 2
        b = 2 * dy * cr * sr * (1 / rx**2 - 1 / ry**2)
        c = (dy * sr / rx) ** 2 + (dy * cr / ry) ** 2 - 1
        disc = b * b - 4 * a * c
        if disc < 0:
            continue
        sq = math.sqrt(disc)
        span(y, cx + (-b - sq) / (2 * a), cx + (-b + sq) / (2 * a), col)

def circle(cx, cy, r, col, ow=0):
    ellipse(cx, cy, r, r, col, ow)

def poly(pts, col, ow=0):
    p = [(x * SS, y * SS) for x, y in pts]
    ys = [q[1] for q in p]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(p)
        for i in range(n):
            x0, y0 = p[i]; x1, y1 = p[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], col)
    if ow:
        for i in range(len(pts)):
            capsule(pts[i], pts[(i + 1) % len(pts)], ow, INK)

def capsule(a, b, r, col):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * r, dx / L * r
    poly([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny),
          (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], col)
    circle(a[0], a[1], r, col)
    circle(b[0], b[1], r, col)

def arc(cx, cy, r, a0, a1, w, col):
    steps = max(8, int(abs(a1 - a0) * r / 3))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), w, col)

def star(cx, cy, r, col, ow=4):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    poly(pts, col, ow)

def cookie(cx, cy, r):
    circle(cx, cy, r, C("d99a4e"), 5)
    for dx, dy in [(-0.4, -0.3), (0.35, -0.45), (0.1, 0.15), (-0.45, 0.4), (0.5, 0.4)]:
        circle(cx + dx * r, cy + dy * r, max(4, r * 0.16), C("5a3418"))

def heart(cx, cy, s, col):
    circle(cx - s * 0.45, cy - s * 0.25, s * 0.55, col)
    circle(cx + s * 0.45, cy - s * 0.25, s * 0.55, col)
    poly([(cx - s * 0.95, cy), (cx + s * 0.95, cy), (cx, cy + s * 1.15)], col)

def draw():
    # wall + floor
    poly([(0, 0), (1024, 0), (1024, 1024), (0, 1024)], C("f6dfae"))
    for gx in range(0, 1025, 128):
        capsule((gx, 0), (gx, 560), 2, C("ecd09a"))
    for gy in range(0, 561, 112):
        capsule((0, gy), (1024, gy), 2, C("ecd09a"))
    poly([(0, 880), (1024, 880), (1024, 1024), (0, 1024)], C("c98a5a"))
    capsule((0, 880), (1024, 880), 5, INK)
    for gx in range(60, 1024, 170):
        capsule((gx, 1024), (gx + 60, 880), 3, C("b57a4c"))
    # hanging lamp
    capsule((860, 0), (860, 70), 5, INK)
    poly([(790, 130), (930, 130), (895, 65), (825, 65)], C("e2574c"), 6)
    circle(860, 138, 20, C("ffe9a3"), 5)
    # counter + cabinets
    poly([(430, 600), (1024, 600), (1024, 1024), (430, 1024)], C("2e7d7b"))
    poly([(410, 552), (1024, 552), (1024, 606), (410, 606)], C("a9743f"), 6)
    capsule((430, 560), (1024, 560), 4, C("c98d52"))
    for dx in (520, 720, 900):
        poly([(dx, 650), (dx + 150, 650), (dx + 150, 850), (dx, 850)], C("35908c"), 5)
        circle(dx + 75, 680, 9, C("f2c14e"), 4)
    # dog tail wag (behind body)
    capsule((150, 820), (60, 700), 34, C("d99a4e"))
    capsule((150, 820), (60, 700), 34, C("d99a4e"))
    arc(120, 640, 95, 2.6, 3.6, 7, INK)
    arc(120, 640, 135, 2.7, 3.5, 7, INK)
    # dog legs/feet
    ellipse(250, 975, 95, 42, C("e8b06a"), 7)
    ellipse(450, 975, 95, 42, C("e8b06a"), 7)
    for fx in (215, 250, 285, 415, 450, 485):
        capsule((fx, 950), (fx, 985), 4, INK)
    # dog body
    ellipse(345, 730, 215, 265, C("e8b06a"), 8)
    ellipse(345, 770, 135, 190, C("fdf0d5"))
    # left arm thumbs up
    capsule((190, 680), (120, 600), 42, C("e8b06a"))
    circle(112, 585, 48, C("e8b06a"), 7)
    capsule((112, 560), (112, 495), 20, C("e8b06a"))
    circle(112, 488, 22, C("e8b06a"), 6)
    for i, fx in enumerate((88, 112, 136)):
        capsule((fx, 585), (fx, 620), 4, INK)
    # right arm reaching to sack
    capsule((500, 660), (625, 725), 42, C("e8b06a"))
    # ears
    ellipse(185, 385, 62, 140, C("8a5a2b"), 8, rot=0.25)
    ellipse(505, 385, 62, 140, C("8a5a2b"), 8, rot=-0.25)
    # head
    circle(345, 370, 182, C("eebd7d"), 8)
    ellipse(345, 300, 120, 80, C("f6cf92"))
    # muzzle
    ellipse(345, 462, 112, 78, C("fdf0d5"), 6)
    ellipse(345, 425, 46, 32, C("3a2418"))
    circle(330, 414, 12, C("ffffff"))
    capsule((345, 455), (345, 488), 6, INK)
    arc(310, 478, 36, 0.15, 1.5, 7, INK)
    arc(382, 478, 36, 1.65, 3.0, 7, INK)
    # tongue lolling
    ellipse(408, 520, 34, 58, C("f28ba8"), 6, rot=-0.35)
    capsule((415, 480), (432, 555), 4, C("d96a8c"))
    # eyes: big, looking up-right at raccoon, proud
    for ex in (272, 418):
        ellipse(ex, 345, 40, 48, C("ffffff"), 6)
        circle(ex + 16, 328, 19, C("3a2418"))
        circle(ex + 22, 320, 7, C("ffffff"))
    arc(272, 292, 44, 3.5, 5.9, 9, INK)   # raised brows
    arc(418, 292, 44, 3.5, 5.9, 9, INK)
    circle(222, 440, 30, C("f5a97f"))      # blush
    circle(470, 440, 30, C("f5a97f"))
    # guard cap, tilted proudly
    ellipse(345, 215, 150, 95, C("27436e"), 8)
    poly([(195, 215), (495, 215), (495, 262), (195, 262)], C("27436e"))
    capsule((200, 258), (490, 258), 7, INK)
    ellipse(520, 262, 82, 24, C("1b2f4f"), 7, rot=0.10)  # brim toward raccoon
    star(345, 195, 36, C("f2c14e"), 5)
    # collar + tag
    arc(345, 520, 128, 0.35, 2.8, 17, C("d64541"))
    circle(345, 655, 27, C("f2c14e"), 6)
    star(345, 655, 15, C("fff3c4"), 0)
    # sack held open under counter edge
    poly([(565, 745), (775, 745), (815, 985), (525, 985)], C("b98a56"), 8)
    poly([(565, 745), (640, 745), (620, 985), (525, 985)], C("a87a48"))
    ellipse(670, 745, 108, 34, C("5a3d20"), 7)
    cookie(620, 738, 30); cookie(690, 730, 34); cookie(745, 742, 27)
    capsule((575, 830), (765, 830), 5, C("96703f"))
    capsule((560, 915), (785, 915), 5, C("96703f"))
    # arm stretched out, paw gripping the sack rim open
    capsule((495, 655), (580, 720), 47, INK)
    capsule((495, 655), (580, 720), 38, C("e8b06a"))
    circle(578, 725, 42, C("e8b06a"), 7)
    for fx in (552, 578, 604):
        capsule((fx, 698), (fx, 732), 5, INK)
    # raccoon tail (striped, curling)
    capsule((880, 520), (985, 430), 46, C("8d99a6"))
    capsule((985, 430), (960, 320), 42, C("8d99a6"))
    for tx, ty in [(940, 478), (980, 400), (968, 338)]:
        ellipse(tx, ty, 40, 17, C("4c5866"), 0, rot=-0.5)
    # raccoon body on counter
    ellipse(795, 478, 122, 92, C("9aa7b4"), 8)
    ellipse(780, 505, 72, 58, C("e8edf2"))
    ellipse(720, 548, 52, 24, C("6b7885"), 6)   # feet
    ellipse(855, 548, 52, 24, C("6b7885"), 6)
    # raccoon head
    poly([(668, 300), (700, 215), (745, 285)], C("9aa7b4"), 7)   # ears
    poly([(790, 285), (835, 215), (862, 305)], C("9aa7b4"), 7)
    poly([(688, 288), (705, 240), (730, 282)], C("f2b8c6"))
    poly([(805, 282), (830, 240), (845, 292)], C("f2b8c6"))
    circle(765, 360, 98, C("aeb9c4"), 8)
    ellipse(765, 425, 58, 42, C("eef2f6"))       # muzzle
    ellipse(765, 408, 20, 14, C("3a2418"))       # nose
    arc(765, 428, 30, 0.3, 2.85, 6, INK)         # smug grin
    # mask band
    ellipse(765, 345, 92, 42, C("3d4754"))
    for ex in (725, 805):
        ellipse(ex, 345, 26, 30, C("ffffff"), 5)
        circle(ex - 8, 352, 12, C("14181d"))     # glancing down-left at sack
        circle(ex - 4, 346, 4, C("ffffff"))
    circle(688, 405, 24, C("f5a97f"))            # stuffed cheeks blush
    circle(842, 405, 24, C("f5a97f"))
    ellipse(700, 420, 30, 26, C("aeb9c4"), 5)    # bulging cheek
    ellipse(832, 420, 30, 26, C("aeb9c4"), 5)
    # raccoon arm dropping a cookie toward sack
    capsule((700, 470), (640, 545), 30, C("9aa7b4"))
    circle(632, 555, 32, C("4c5866"), 6)
    # other paw hugging a cookie stack to chest
    capsule((845, 465), (800, 520), 30, C("9aa7b4"))
    cookie(790, 525, 34)
    circle(822, 512, 28, C("4c5866"), 6)
    # falling cookies + motion dots
    cookie(640, 615, 26)
    cookie(662, 678, 23)
    for dx, dy in [(612, 585), (688, 640), (625, 705)]:
        circle(dx, dy, 7, INK)
    # cookie jar tipped open on counter + spill
    poly([(895, 430), (985, 430), (975, 552), (905, 552)], C("bfe3ea"), 7)
    ellipse(940, 430, 47, 15, C("8fc7d4"), 6)
    cookie(925, 500, 30); cookie(958, 470, 26); cookie(940, 535, 24)
    ellipse(1000, 545, 34, 12, C("e2574c"), 5)   # lid beside jar
    cookie(880, 540, 22)
    # a cupcake queued behind the jar for the next drop
    poly([(852, 552), (862, 512), (902, 512), (912, 552)], C("e2574c"), 5)
    circle(882, 505, 26, C("fdf0d5"), 5)
    circle(882, 478, 12, C("d64541"), 4)
    # sparkles + hearts: pure delight
    heart(565, 300, 26, C("ef6f8f"))
    heart(120, 300, 20, C("ef6f8f"))
    star(600, 170, 22, C("f2c14e"), 4)
    star(90, 150, 18, C("f2c14e"), 4)

def save(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * W * SS + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]; g += buf[i + 1]; b += buf[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

if __name__ == "__main__":
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    save(os.path.join(out, "entry.png"))
