#!/usr/bin/env python3
"""Draw a one-page summary of Friday 4 December 2026 world news as a PNG.

Standard library only. Deterministic: the same bytes are written on every run.
Writes /output/entry.png when /output exists, otherwise ./entry.png.
"""
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)

# 5x7 bitmap glyphs, rows top to bottom, '#' = ink.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": ["....."] * 7,
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
}


def put(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(rgb)


def rect(x, y, w, h, rgb):
    for yy in range(max(0, y), min(H, y + h)):
        base = yy * W * 3
        row = bytes(rgb) * max(0, min(W, x + w) - max(0, x))
        start = base + max(0, x) * 3
        px[start:start + len(row)] = row


def disc(cx, cy, r, rgb):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                put(xx, yy, rgb)


def ring(cx, cy, r, rgb, thick=5):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            if (r - thick) ** 2 <= d2 <= r * r:
                put(xx, yy, rgb)


def line(x0, y0, x1, y1, rgb, thick=4):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        rect(x - thick // 2, y - thick // 2, thick, thick, rgb)


def text(x, y, s, rgb, scale=2):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT["?"])
        for gy, row in enumerate(glyph):
            for gx, cell in enumerate(row):
                if cell == "#":
                    rect(cx + gx * scale, y + gy * scale, scale, scale, rgb)
        cx += 6 * scale
    return cx


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def centered(y, s, rgb, scale):
    text((W - text_w(s, scale)) // 2, y, s, rgb, scale)


INK = (24, 28, 38)
PAPER = (247, 243, 233)
NAVY = (16, 36, 72)
GOLD = (232, 170, 40)
WHITE = (255, 255, 255)
GREY = (96, 102, 116)

# tag, accent colour, headline lines, icon kind
CARDS = [
    ("CLIMATE", (214, 90, 32),
     ["STRONGEST EL NINO", "ON RECORD TO PEAK", "DEC-JAN, UN WARNS"], "sun"),
    ("UKRAINE WAR", (38, 92, 168),
     ["RUBIO WARNS AGAINST", "WIDENING WAR; POLAND", "SEEKS NATO SHIELD"], "shield"),
    ("AI + CHIPS", (104, 52, 168),
     ["NVIDIA CHIEF FACES", "SENATE GRILLING OVER", "CHIPS SMUGGLED TO CHINA"], "chip"),
    ("INDIA", (20, 140, 84),
     ["PARLIAMENT PASSES", "WOMEN'S RESERVATION", "AND DELIMITATION BILLS"], "columns"),
    ("NEPAL FLOODS", (24, 128, 160),
     ["AUGUST FLOOD TOLL", "RISES TO 5,366 DEAD,", "THOUSANDS MISSING"], "wave"),
    ("SUDAN + HUNGER", (188, 44, 52),
     ["UAE QUITS SUDAN", "QUAD; UN SEEKS $2.8BN", "FOR HORN HUNGER AID"], "cross"),
    ("TURKEY QUAKE", (150, 96, 24),
     ["MAGNITUDE 5.5 QUAKE", "STRIKES CORUM IN", "CENTRAL TURKEY"], "crack"),
    ("CHESS", (52, 52, 60),
     ["GUKESH DRAWS GAME 7", "WITH SINDAROV AT", "WORLD CHAMPIONSHIP"], "pawn"),
]


def icon(kind, cx, cy, rgb):
    if kind == "sun":
        disc(cx, cy, 17, GOLD)
        for dx, dy in [(0, -30), (0, 30), (-30, 0), (30, 0),
                       (-22, -22), (22, -22), (-22, 22), (22, 22)]:
            line(cx + dx * 2 // 3, cy + dy * 2 // 3, cx + dx, cy + dy, rgb, 5)
    elif kind == "shield":
        rect(cx - 20, cy - 26, 40, 34, rgb)
        for i in range(18):
            rect(cx - 20 + i, cy + 8 + i, 40 - 2 * i, 1, rgb)
        rect(cx - 3, cy - 18, 6, 30, WHITE)
        rect(cx - 13, cy - 8, 26, 6, WHITE)
    elif kind == "chip":
        rect(cx - 20, cy - 20, 40, 40, rgb)
        rect(cx - 9, cy - 9, 18, 18, WHITE)
        for off in (-14, 0, 14):
            rect(cx + off - 2, cy - 32, 4, 12, rgb)
            rect(cx + off - 2, cy + 20, 4, 12, rgb)
            rect(cx - 32, cy + off - 2, 12, 4, rgb)
            rect(cx + 20, cy + off - 2, 12, 4, rgb)
    elif kind == "columns":
        rect(cx - 30, cy - 28, 60, 7, rgb)
        for off in (-24, -8, 8, 24):
            rect(cx + off - 3, cy - 16, 6, 36, rgb)
        rect(cx - 30, cy + 24, 60, 7, rgb)
    elif kind == "wave":
        for row, yy in enumerate((cy - 16, cy, cy + 16)):
            for xx in range(cx - 32, cx + 32, 4):
                wave_y = yy + (6 if ((xx - cx) // 16 + row) % 2 else -6)
                rect(xx, wave_y, 4, 5, rgb)
    elif kind == "cross":
        ring(cx, cy, 30, rgb, 5)
        rect(cx - 6, cy - 20, 12, 40, rgb)
        rect(cx - 20, cy - 6, 40, 12, rgb)
    elif kind == "crack":
        pts = [(cx - 6, cy - 32), (cx + 8, cy - 14), (cx - 8, cy + 2),
               (cx + 10, cy + 16), (cx - 2, cy + 32)]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            line(x0, y0, x1, y1, rgb, 6)
        line(cx + 8, cy - 14, cx + 26, cy - 22, rgb, 4)
        line(cx - 8, cy + 2, cx - 28, cy + 8, rgb, 4)
    elif kind == "pawn":
        disc(cx, cy - 20, 12, rgb)
        rect(cx - 14, cy - 6, 28, 7, rgb)
        for i in range(22):
            w = 12 + i
            rect(cx - w // 2, cy + 1 + i, w, 1, rgb)
        rect(cx - 20, cy + 24, 40, 7, rgb)


def draw():
    rect(0, 0, W, H, PAPER)
    rect(0, 0, W, 168, NAVY)
    rect(0, 168, W, 8, GOLD)
    centered(26, "WORLD NEWS IN ONE IMAGE", WHITE, 6)
    centered(92, "FRIDAY 4 DECEMBER 2026", GOLD, 5)
    centered(140, "THE DAY AT A GLANCE", (190, 205, 230), 2)

    margin, gap, top = 36, 24, 204
    card_w = (W - 2 * margin - gap) // 2
    card_h = 176
    for i, (tag, accent, lines, kind) in enumerate(CARDS):
        x = margin + (i % 2) * (card_w + gap)
        y = top + (i // 2) * (card_h + 18)
        rect(x, y, card_w, card_h, WHITE)
        rect(x, y, card_w, 6, accent)
        rect(x, y + card_h - 3, card_w, 3, (222, 216, 200))
        text(x + 22, y + 20, tag, accent, 2)
        icon(kind, x + card_w - 58, y + 62, accent)
        for j, ln in enumerate(lines):
            text(x + 22, y + 58 + j * 34, ln, INK, 3)

    foot_y = top + 4 * (card_h + 18) + 2
    rect(0, foot_y, W, H - foot_y, NAVY)
    centered(foot_y + 14, "CLIMATE - WAR - AI - POLITICS - DISASTER - SPORT",
             (190, 205, 230), 2)


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * W * 3:(y + 1) * W * 3])

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    with open(out, "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
