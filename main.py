#!/usr/bin/env python3
"""Eight Arms, One Ramen Pot - pure-Python PNG scene, no dependencies."""
import math, os, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)

def blend(x, y, c, a=255):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 255:
            px[i:i+3] = bytes(c)
        else:
            for k in range(3):
                px[i+k] = (c[k] * a + px[i+k] * (255 - a)) // 255

def rect(x0, y0, x1, y1, c, a=255):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, c, a)

def ellipse(cx, cy, rx, ry, c, a=255):
    for y in range(int(cy-ry), int(cy+ry)+1):
        t = (y-cy)/ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1-t*t)
        for x in range(int(cx-dx), int(cx+dx)+1):
            blend(x, y, c, a)

def circle(cx, cy, r, c, a=255):
    ellipse(cx, cy, r, r, c, a)

def line(x0, y0, x1, y1, w, c, a=255):
    n = max(2, int(math.hypot(x1-x0, y1-y0)))
    for i in range(n+1):
        t = i/n
        circle(x0+(x1-x0)*t, y0+(y1-y0)*t, w/2, c, a)

def curve(pts, w, c, a=255):
    p = [pts[0]] + list(pts) + [pts[-1]]
    for s in range(len(p)-3):
        for i in range(24):
            t = i/24
            x = y = 0.0
            for k, coef in enumerate(((-t+2*t*t-t**3)/2, (2-5*t*t+3*t**3)/2,
                                      (t+4*t*t-3*t**3)/2, (-t*t+t**3)/2)):
                x += coef * p[s+k][0]; y += coef * p[s+k][1]
            circle(x, y, w/2, c, a)

def poly(pts, c, a=255):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        xs = []
        for i in range(len(pts)):
            x0, y0 = pts[i]; x1, y1 = pts[(i+1) % len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y-y0)*(x1-x0)/(y1-y0))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            rect(int(xs[i]), y, int(xs[i+1])+1, y+1, c, a)

def steam(cx, cy, s=1.0):
    for dx, ph in ((-30, 0), (0, 2.1), (30, 4.2)):
        pts = [(cx+dx*s+10*s*math.sin(ph+t*3.0), cy-t*92*s)
               for t in [i/16 for i in range(17)]]
        for a, b in zip(pts, pts[1:]):
            line(a[0], a[1], b[0], b[1], 9*s, (255, 248, 235), 90)

def bowl(cx, cy, r, broth=(238, 164, 62)):
    ellipse(cx, cy, r, r*0.34, (38, 52, 92))
    poly([(cx-r, cy), (cx+r, cy), (cx+r*0.55, cy+r*0.72), (cx-r*0.55, cy+r*0.72)], (44, 66, 118))
    ellipse(cx, cy, r*0.94, r*0.30, broth)
    for i in range(5):
        ellipse(cx-r*0.5+i*r*0.25, cy-4+((i*37) % 13)-6, r*0.20, r*0.075, (252, 222, 140))
    circle(cx-r*0.42, cy-6, r*0.17, (255, 250, 238))
    circle(cx-r*0.42, cy-6, r*0.085, (244, 150, 40))
    for i in range(7):
        circle(cx+r*0.25+((i*53) % int(r*0.6))-r*0.3, cy-8+((i*29) % 17), 6, (74, 170, 84))
    rect(int(cx-r*0.4), int(cy+r*0.72), int(cx+r*0.4), int(cy+r*0.82), (30, 40, 76))

def lantern(cx, cy, r):
    circle(cx, cy, r*1.9, (255, 176, 72), 45)
    ellipse(cx, cy, r*0.82, r, (226, 72, 52))
    for t in (-0.55, -0.25, 0, 0.25, 0.55):
        curve([(cx+t*r*0.8, cy-r*0.92), (cx+t*r*1.05, cy), (cx+t*r*0.8, cy+r*0.92)], 4, (160, 38, 30), 170)
    rect(int(cx-r*0.34), int(cy-r*1.12), int(cx+r*0.34), int(cy-r*0.92), (70, 42, 30))
    rect(int(cx-r*0.34), int(cy+r*0.92), int(cx+r*0.34), int(cy+r*1.12), (70, 42, 30))

def draw():
    for y in range(H):
        t = y/H
        rect(0, y, W, y+1, (int(96+70*t), int(44+34*t), int(38+16*t)))
    for i in range(6):
        x = 42 + i*160
        rect(x, 0, x+138, 150, (34, 58, 96))
        rect(x, 132, x+138, 150, (238, 226, 200))
        circle(x+69, 72, 30, (238, 226, 200))
        circle(x+69, 72, 19, (34, 58, 96))
    lantern(108, 268, 56); lantern(916, 268, 56)
    rect(0, 742, W, 1024, (122, 74, 44))
    rect(0, 742, W, 776, (164, 104, 58))
    for i in range(9):
        rect(0, 800+i*26, W, 803+i*26, (104, 60, 36), 140)
    ellipse(196, 690, 150, 42, (52, 54, 62))
    poly([(46, 690), (346, 690), (318, 830), (74, 830)], (74, 78, 90))
    ellipse(196, 688, 138, 36, (244, 176, 70))
    for i in range(9):
        circle(96+((i*67) % 200), 676+((i*23) % 24), 9, (255, 214, 120), 200)
    steam(196, 640, 1.15)
    OCTO, DARK, LIGHT = (232, 116, 140), (196, 76, 108), (250, 168, 182)
    arms = [
        [(430, 560), (330, 600), (252, 560), (214, 622)],
        [(420, 620), (320, 700), (300, 790), (356, 830)],
        [(460, 680), (420, 800), (470, 880), (540, 872)],
        [(560, 690), (600, 820), (690, 880), (760, 850)],
        [(610, 610), (730, 640), (820, 600), (862, 660)],
        [(620, 540), (740, 500), (830, 520), (884, 470)],
        [(600, 470), (700, 400), (790, 410), (838, 350)],
        [(430, 480), (330, 420), (250, 430), (196, 372)],
    ]
    for pts in arms:
        curve(pts, 52, DARK)
        curve([(x, y-7) for x, y in pts], 40, OCTO)
    ellipse(512, 470, 168, 196, OCTO)
    ellipse(462, 400, 92, 120, LIGHT, 120)
    for sx, sy in ((408, 330), (616, 330), (512, 292), (380, 470), (644, 470)):
        circle(sx, sy, 15, DARK, 130)
    rect(348, 330, 676, 392, (248, 244, 232))
    rect(348, 380, 676, 392, (214, 60, 54))
    circle(512, 361, 27, (214, 60, 54))
    poly([(676, 336), (762, 306), (742, 372), (676, 386)], (248, 244, 232))
    poly([(676, 372), (750, 392), (700, 436), (668, 400)], (240, 234, 218))
    for ex in (452, 572):
        ellipse(ex, 468, 34, 40, (255, 252, 246))
        circle(ex+8, 474, 17, (38, 30, 40))
        circle(ex+14, 466, 6, (255, 255, 255))
    line(414, 416, 486, 436, 13, (120, 44, 66))
    line(610, 416, 538, 436, 13, (120, 44, 66))
    ellipse(512, 556, 30, 20, (146, 48, 72))
    ellipse(512, 564, 19, 10, (226, 110, 128))
    circle(396, 536, 30, (246, 140, 150), 150)
    circle(628, 536, 30, (246, 140, 150), 150)
    for pts in arms:
        ex, ey = pts[-1]
        circle(ex, ey, 27, OCTO)
        for t in (0.45, 0.65, 0.85):
            i = min(len(pts)-2, int(t*(len(pts)-1)))
            circle(pts[i][0]+(pts[i+1][0]-pts[i][0])*.6, pts[i][1]+14, 9, (252, 206, 214), 220)
    line(214, 622, 176, 668, 11, (120, 84, 50))
    ellipse(168, 682, 34, 17, (150, 154, 166))
    ellipse(356, 812, 58, 20, (120, 124, 138))
    for i in range(7):
        curve([(316+i*13, 806), (322+i*13, 756), (314+i*13, 724)], 7, (252, 222, 140))
    bowl(790, 838, 104); steam(790, 792, 0.8)
    line(862, 660, 806, 800, 8, (110, 70, 40))
    line(878, 646, 838, 796, 8, (110, 70, 40))
    ellipse(896, 462, 46, 20, (214, 176, 84))
    poly([(858, 462), (934, 462), (912, 414), (880, 414)], (238, 198, 96))
    circle(896, 406, 11, (160, 118, 48))
    for a in (-0.7, 0, 0.7):
        curve([(896+58*math.sin(a), 400-58*math.cos(a)), (896+78*math.sin(a), 392-78*math.cos(a))], 6, (255, 220, 130), 210)
    ellipse(852, 336, 34, 44, (255, 250, 238))
    circle(852, 348, 16, (244, 150, 40))
    rect(96, 330, 300, 356, (196, 148, 92))
    for i in range(10):
        circle(126+((i*41) % 150), 336+((i*17) % 14), 8, (74, 170, 84))
    poly([(196, 372), (268, 322), (292, 330), (228, 384)], (196, 202, 214))
    rect(176, 362, 206, 386, (70, 48, 34))
    bowl(540, 896, 88); steam(540, 856, 0.65)
    bowl(150, 922, 76); bowl(930, 936, 70)
    steam(150, 884, 0.55); steam(930, 900, 0.5)
    for sx, sy in ((330, 300), (694, 286), (640, 240)):          # effort sweat drops
        poly([(sx, sy-26), (sx+15, sy+12), (sx-15, sy+12)], (150, 210, 245), 220)
        circle(sx, sy+10, 15, (150, 210, 245), 220)
    rect(286, 186, 738, 196, (90, 56, 36))                       # order-ticket rail
    for i in range(5):
        x = 306 + i*88
        rect(x, 196, x+58, 262, (250, 246, 232))
        for j in range(3):
            rect(x+9, 212+j*16, x+49-(j*9), 217+j*16, (150, 140, 128))
    for i in range(46):
        circle((i*173) % 1024, 210+((i*211) % 520), 4+(i % 4), (255, 214, 140), 90)

def save(path):
    raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        c = tag + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)

if __name__ == "__main__":
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    save(os.path.join(out, "entry.png"))
