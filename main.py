#!/usr/bin/env python3
"""One Image: A Friendly Robot Trying to Bake Bread.

One warm kitchen frame, drawn procedurally with the standard library
only: a tiny earnest robot dusted in flour, crooked chef hat and
checkered apron, proudly hoisting a hilariously lopsided sourdough
loaf overhead -- one side puffed golden-brown, the other slumped
pale. Tipped flour sack, flour footprints, mixing bowl, glowing
oven. No text, no collage, one frame. The PNG is encoded by hand
(zlib + struct), so the run needs nothing else and is deterministic.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

WALL = (250, 231, 199)
WALL_LOW = (244, 214, 171)
FLOOR = (196, 120, 78)
FLOOR_LINE = (172, 99, 62)
WOOD = (146, 94, 58)
WOOD_DARK = (112, 69, 40)
CREAM = (255, 248, 235)
FLOUR = (255, 255, 250)
METAL = (176, 190, 199)
METAL_DARK = (120, 136, 148)
METAL_LIGHT = (214, 226, 232)
EYE = (38, 48, 56)
CHEEK = (244, 160, 140)
APRON_RED = (198, 74, 64)
APRON_WHITE = (255, 244, 230)
BREAD_GOLD = (214, 144, 66)
BREAD_DARK = (172, 104, 42)
BREAD_PALE = (240, 214, 170)
OVEN = (92, 84, 88)
OVEN_GLOW = (255, 166, 66)
OVEN_GLASS = (70, 44, 34)
BOWL = (96, 140, 168)
BOWL_DARK = (70, 108, 134)
SACK = (222, 198, 158)
SACK_DARK = (190, 164, 122)
SHADOW = (222, 190, 150)


class Canvas:
    """Tiny RGB raster with the few primitives this scene needs."""

    def __init__(self, width, height, color):
        self.w = width
        self.h = height
        self.px = bytearray(color * (width * height))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1)):
            row = y * self.w
            for x in range(max(0, x0), min(self.w, x1)):
                i = (row + x) * 3
                self.px[i:i + 3] = bytes(color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def thick_line(self, x0, y0, x1, y1, width, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            t = s / steps
            self.circle(int(x0 + (x1 - x0) * t),
                        int(y0 + (y1 - y0) * t), width // 2, color)

    def triangle(self, ax, ay, bx, by, cx, cy, color):
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if den == 0:
            return
        for y in range(min(ay, by, cy), max(ay, by, cy) + 1):
            for x in range(min(ax, bx, cx), max(ax, bx, cx) + 1):
                a = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                b = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
                if a >= 0 and b >= 0 and a + b <= 1:
                    self.set(x, y, color)

    def rounded_rect(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color)


def draw_kitchen(c):
    c.rect(0, 0, W, 700, WALL)
    c.rect(0, 560, W, 700, WALL_LOW)
    c.rect(0, 700, W, H, FLOOR)
    for i in range(6):
        c.rect(0, 724 + i * 52, W, 729 + i * 52, FLOOR_LINE)
    for i in range(5):
        c.thick_line(90 + i * 220, 700, 20 + i * 220, H, 5, FLOOR_LINE)
    # Window with morning light, upper left.
    c.rounded_rect(70, 80, 330, 360, 18, WOOD_DARK)
    c.rounded_rect(92, 102, 308, 338, 12, (196, 226, 240))
    c.circle(252, 160, 34, (255, 214, 110))
    c.ellipse(160, 300, 90, 34, (168, 205, 150))
    c.ellipse(268, 318, 80, 30, (146, 190, 132))
    c.rect(192, 102, 208, 338, WOOD_DARK)
    c.rect(92, 212, 308, 228, WOOD_DARK)
    # Shelf with jars, upper right.
    c.rect(660, 250, 960, 272, WOOD)
    c.rect(660, 272, 960, 282, WOOD_DARK)
    for x, col, hgt in ((690, APRON_RED, 86), (762, BOWL, 64),
                        (828, BREAD_GOLD, 96), (902, (120, 168, 110), 72)):
        c.rounded_rect(x, 250 - hgt, x + 46, 250, 10, col)
        c.rect(x + 6, 236 - hgt, x + 40, 250 - hgt, WOOD_DARK)
        c.rect(x + 8, 266 - hgt, x + 16, 242, CREAM)
    # Hanging utensils.
    for x in (700, 790, 880):
        c.thick_line(x, 300, x, 356, 6, METAL_DARK)
    c.ellipse(700, 386, 26, 34, METAL)
    c.rounded_rect(768, 356, 812, 420, 8, WOOD)
    c.circle(880, 392, 30, METAL)
    c.circle(880, 392, 20, WALL)


def draw_oven(c):
    c.rounded_rect(742, 470, 986, 880, 26, OVEN)
    c.rounded_rect(742, 470, 986, 540, 26, (110, 100, 106))
    for x in (792, 864, 936):
        c.circle(x, 505, 17, METAL_DARK)
        c.circle(x, 505, 10, METAL_LIGHT)
        c.thick_line(x, 505, x + 8, 497, 4, EYE)
    c.rounded_rect(776, 566, 952, 786, 18, OVEN_GLASS)
    c.rounded_rect(792, 582, 936, 770, 14, OVEN_GLOW)
    c.ellipse(864, 700, 62, 40, (255, 196, 96))
    c.ellipse(864, 712, 44, 26, BREAD_GOLD)
    c.rect(776, 800, 952, 818, METAL_DARK)
    c.thick_line(800, 852, 928, 852, 10, METAL)
    for x in (800, 864, 928):
        for s in range(26):
            t = s / 25
            c.circle(int(x + 14 * math.sin(t * 6.28)),
                     int(452 - t * 70), 5, (232, 190, 150))


def draw_counter(c):
    c.rect(40, 620, 360, 656, WOOD)
    c.rect(40, 656, 360, 676, WOOD_DARK)
    c.rect(64, 676, 96, 880, WOOD_DARK)
    c.rect(304, 676, 336, 880, WOOD_DARK)
    # Mixing bowl, dough rising over the rim.
    c.ellipse(200, 592, 108, 30, BOWL_DARK)
    c.ellipse(200, 584, 96, 34, BREAD_PALE)
    c.ellipse(168, 566, 44, 26, CREAM)
    c.ellipse(228, 560, 38, 24, CREAM)
    for y in range(592, 640):
        half = int(108 * math.sqrt(max(0.0, 1 - ((y - 592) / 66) ** 2)))
        c.rect(200 - half, y, 200 + half, y + 1, BOWL)
    c.ellipse(200, 636, 52, 10, BOWL_DARK)
    c.thick_line(258, 470, 216, 574, 13, WOOD)
    c.ellipse(266, 452, 24, 34, WOOD)
    c.ellipse(266, 452, 14, 24, WOOD_DARK)
    for x in (96, 140):
        c.ellipse(x, 606, 20, 26, CREAM)
        c.ellipse(x - 6, 596, 7, 10, FLOUR)


def draw_flour_mess(c):
    c.ellipse(210, 922, 170, 42, FLOUR)
    c.ellipse(120, 906, 80, 30, FLOUR)
    c.triangle(120, 838, 300, 838, 250, 934, SACK)
    c.triangle(120, 838, 300, 838, 210, 880, SACK_DARK)
    c.ellipse(210, 838, 92, 24, SACK_DARK)
    c.ellipse(210, 834, 78, 19, FLOUR)
    c.thick_line(150, 884, 270, 884, 7, SACK_DARK)
    for x, y, flip in ((360, 948, 1), (430, 918, -1), (492, 952, 1),
                       (640, 962, -1), (712, 930, 1)):
        c.ellipse(x, y, 26, 13, FLOUR)
        for dx in (-16, 0, 16):
            c.circle(x + dx, y - 18 * flip, 7, FLOUR)
    for x, y, r in ((420, 300, 7), (470, 240, 5), (610, 270, 6),
                    (660, 340, 5), (380, 420, 5), (690, 460, 6),
                    (540, 190, 5), (600, 150, 4)):
        c.circle(x, y, r, FLOUR)


def draw_loaf(c):
    # Lopsided loaf hoisted high: golden puff left, pale slump right.
    c.ellipse(512, 196, 196, 96, BREAD_DARK)
    c.ellipse(440, 178, 128, 92, BREAD_GOLD)
    c.ellipse(596, 214, 104, 62, BREAD_PALE)
    c.ellipse(420, 150, 84, 48, (228, 168, 92))
    c.ellipse(610, 196, 66, 36, (246, 226, 190))
    for dx in (-70, -18, 34):
        c.thick_line(440 + dx, 128, 470 + dx, 176, 11, BREAD_PALE)
    c.ellipse(682, 268, 20, 34, BREAD_PALE)
    c.circle(682, 306, 13, BREAD_PALE)
    for x in (400, 512, 624):
        for s in range(30):
            t = s / 29
            c.circle(int(x + 16 * math.sin(t * 6.28 + x)),
                     int(84 - t * 62), 6, (255, 252, 244))
    # Sparkles of pride around the golden side.
    for x, y in ((318, 120), (352, 210), (660, 110), (716, 196)):
        c.thick_line(x - 16, y, x + 16, y, 7, (255, 206, 84))
        c.thick_line(x, y - 16, x, y + 16, 7, (255, 206, 84))
        c.circle(x, y, 6, (255, 226, 140))


def draw_robot(c):
    cx = 512
    c.ellipse(cx, 952, 190, 34, SHADOW)
    c.thick_line(cx - 62, 800, cx - 76, 916, 34, METAL_DARK)
    c.thick_line(cx + 62, 800, cx + 92, 900, 34, METAL_DARK)
    c.ellipse(cx - 88, 934, 62, 24, METAL_DARK)
    c.ellipse(cx + 112, 916, 62, 24, METAL_DARK)
    c.ellipse(cx - 88, 926, 50, 16, METAL)
    c.ellipse(cx + 112, 908, 50, 16, METAL)
    # Arms raised high, holding the loaf overhead.
    c.thick_line(cx - 118, 600, cx - 196, 420, 40, METAL)
    c.thick_line(cx - 196, 420, cx - 150, 282, 36, METAL)
    c.thick_line(cx + 118, 600, cx + 196, 420, 40, METAL)
    c.thick_line(cx + 196, 420, cx + 150, 282, 36, METAL)
    c.circle(cx - 196, 420, 30, METAL_DARK)
    c.circle(cx + 196, 420, 30, METAL_DARK)
    for hx in (cx - 148, cx + 148):
        c.ellipse(hx, 268, 44, 38, APRON_RED)
        c.ellipse(hx, 252, 30, 22, (216, 96, 84))
        c.rect(hx - 40, 292, hx + 40, 312, CREAM)
    # Round belly with checkered apron.
    c.ellipse(cx, 680, 150, 168, METAL)
    c.ellipse(cx, 664, 132, 150, METAL_LIGHT)
    for row in range(7):
        for col in range(6):
            x0 = cx - 96 + col * 32
            y0 = 612 + row * 32
            dx = (x0 + 16 - cx) / 138
            dy = (y0 + 16 - 680) / 156
            if dx * dx + dy * dy < 0.92:
                colr = APRON_RED if (row + col) % 2 == 0 else APRON_WHITE
                c.rect(x0, y0, x0 + 32, y0 + 32, colr)
    c.thick_line(cx - 96, 612, cx + 96, 612, 10, APRON_RED)
    # Flour handprint on the apron.
    c.ellipse(cx + 40, 716, 26, 30, FLOUR)
    for dx, dy in ((-30, -34), (-12, -44), (8, -46), (26, -38), (40, -16)):
        c.thick_line(cx + 40, 700, cx + 40 + dx, 716 + dy, 13, FLOUR)
    # Neck, head, dial ears, antenna.
    c.rect(cx - 34, 512, cx + 34, 548, METAL_DARK)
    c.rounded_rect(cx - 118, 348, cx + 118, 528, 52, METAL)
    c.rounded_rect(cx - 102, 364, cx + 102, 512, 44, METAL_LIGHT)
    c.circle(cx - 126, 438, 24, METAL_DARK)
    c.circle(cx + 126, 438, 24, METAL_DARK)
    c.circle(cx - 126, 438, 12, APRON_RED)
    c.circle(cx + 126, 438, 12, APRON_RED)
    c.thick_line(cx + 64, 356, cx + 92, 292, 9, METAL_DARK)
    c.circle(cx + 96, 284, 16, APRON_RED)
    c.circle(cx + 90, 278, 6, CREAM)
    # Big hopeful eyes looking up at the loaf.
    for ex in (cx - 48, cx + 48):
        c.circle(ex, 428, 30, FLOUR)
        c.circle(ex, 416, 16, EYE)
        c.circle(ex - 6, 409, 6, FLOUR)
    c.ellipse(cx - 78, 472, 22, 13, CHEEK)
    c.ellipse(cx + 78, 472, 22, 13, CHEEK)
    c.ellipse(cx, 478, 34, 24, EYE)
    c.ellipse(cx, 466, 36, 20, METAL_LIGHT)
    c.ellipse(cx, 490, 20, 10, (216, 96, 84))
    c.ellipse(cx - 60, 372, 40, 14, FLOUR)
    c.ellipse(cx + 70, 384, 30, 11, FLOUR)
    c.circle(cx - 88, 402, 9, FLOUR)
    # Crooked chef hat, tilted with effort.
    c.ellipse(cx - 30, 330, 96, 34, CREAM)
    c.ellipse(cx - 86, 292, 56, 48, FLOUR)
    c.ellipse(cx - 18, 268, 66, 56, FLOUR)
    c.ellipse(cx + 48, 292, 52, 44, FLOUR)
    c.ellipse(cx - 18, 300, 78, 40, CREAM)
    c.thick_line(cx - 112, 338, cx + 62, 322, 16, (238, 226, 206))


def encode_png(c):
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)
        raw.extend(c.px[y * stride:(y + 1) * stride])

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    canvas = Canvas(W, H, WALL)
    draw_kitchen(canvas)
    draw_oven(canvas)
    draw_counter(canvas)
    draw_flour_mess(canvas)
    draw_robot(canvas)
    draw_loaf(canvas)
    data = encode_png(canvas)
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    assert len(data) <= 1024 * 1024
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        with open(path, "wb") as f:
            f.write(data)
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = os.path.join("output", "entry.png")
        with open(path, "wb") as f:
            f.write(data)
    print(path, len(data))


if __name__ == "__main__":
    main()
