#!/usr/bin/env python3
"""Monday 7 December 2026 front page. Stdlib-only PNG writer (no Pillow)."""
import os, struct, zlib, textwrap

W = H = 1024
px = bytearray([248, 243, 230] * W * H)

def C(r, g, b): return (r, g, b)
INK = C(24, 24, 28); RED = C(178, 34, 34); BLUE = C(28, 74, 120)
TEAL = C(20, 110, 105); GOLD = C(196, 138, 30); GREY = C(90, 88, 82)
PAPER = C(248, 243, 230); WHITE = C(255, 255, 255)

def put(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3; px[i:i+3] = bytes(col)

def rect(x, y, w, h, col):
    for yy in range(max(0, y), min(H, y + h)):
        base = yy * W * 3
        for xx in range(max(0, x), min(W, x + w)):
            i = base + xx * 3; px[i:i+3] = bytes(col)

def line(x1, y1, x2, y2, col, t=2):
    n = max(abs(x2-x1), abs(y2-y1), 1)
    for k in range(n + 1):
        x = x1 + (x2-x1)*k//n; y = y1 + (y2-y1)*k//n
        rect(x-t//2, y-t//2, t, t, col)

def circle(cx, cy, r, col, fill=True):
    for y in range(cy-r, cy+r+1):
        for x in range(cx-r, cx+r+1):
            d = (x-cx)**2 + (y-cy)**2
            if (d <= r*r) if fill else (r*r-2*r <= d <= r*r):
                put(x, y, col)

# 5x7 bitmap font, rows top-to-bottom
F = {
'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",
'C':"01110 10001 10000 10000 10000 10001 01110",'D':"11100 10010 10001 10001 10001 10010 11100",
'E':"11111 10000 10000 11110 10000 10000 11111",'F':"11111 10000 10000 11110 10000 10000 10000",
'G':"01110 10001 10000 10111 10001 10001 01111",'H':"10001 10001 10001 11111 10001 10001 10001",
'I':"01110 00100 00100 00100 00100 00100 01110",'J':"00111 00010 00010 00010 00010 10010 01100",
'K':"10001 10010 10100 11000 10100 10010 10001",'L':"10000 10000 10000 10000 10000 10000 11111",
'M':"10001 11011 10101 10101 10001 10001 10001",'N':"10001 11001 10101 10011 10001 10001 10001",
'O':"01110 10001 10001 10001 10001 10001 01110",'P':"11110 10001 10001 11110 10000 10000 10000",
'Q':"01110 10001 10001 10001 10101 10010 01101",'R':"11110 10001 10001 11110 10100 10010 10001",
'S':"01111 10000 10000 01110 00001 00001 11110",'T':"11111 00100 00100 00100 00100 00100 00100",
'U':"10001 10001 10001 10001 10001 10001 01110",'V':"10001 10001 10001 10001 10001 01010 00100",
'W':"10001 10001 10001 10101 10101 11011 10001",'X':"10001 01010 00100 00100 00100 01010 10001",
'Y':"10001 01010 00100 00100 00100 00100 00100",'Z':"11111 00001 00010 00100 01000 10000 11111",
'0':"01110 10001 10011 10101 11001 10001 01110",'1':"00100 01100 00100 00100 00100 00100 01110",
'2':"01110 10001 00001 00010 00100 01000 11111",'3':"11111 00010 00100 00010 00001 10001 01110",
'4':"00010 00110 01010 10010 11111 00010 00010",'5':"11111 10000 11110 00001 00001 10001 01110",
'6':"00110 01000 10000 11110 10001 10001 01110",'7':"11111 00001 00010 00100 01000 01000 01000",
'8':"01110 10001 10001 01110 10001 10001 01110",'9':"01110 10001 10001 01111 00001 00010 01100",
'.':"00000 00000 00000 00000 00000 01100 01100",',':"00000 00000 00000 00000 01100 00100 01000",
"'":"00100 00100 01000 00000 00000 00000 00000",'-':"00000 00000 00000 01110 00000 00000 00000",
':':"00000 01100 01100 00000 01100 01100 00000",'/':"00001 00010 00010 00100 01000 01000 10000",
'%':"11001 11010 00010 00100 01000 01011 10011",'+':"00000 00100 00100 01110 00100 00100 00000",
'(':"00010 00100 01000 01000 01000 00100 00010",')':"01000 00100 00010 00010 00010 00100 01000",
'!':"00100 00100 00100 00100 00100 00000 00100",'&':"01100 10010 10100 01000 10101 10010 01101",
' ':"00000 00000 00000 00000 00000 00000 00000",
}
F = {k: v.split() for k, v in F.items()}

def text(x, y, s, scale=2, col=INK, bold=False, spacing=1):
    cx = x
    for ch in s.upper():
        glyph = F.get(ch, F[' '])
        for row in range(7):
            for col_i in range(5):
                if glyph[row][col_i] == '1':
                    rect(cx+col_i*scale, y+row*scale, scale+(1 if bold else 0), scale, col)
        cx += (5+spacing)*scale
    return cx - x

def text_w(s, scale=2, spacing=1): return len(s)*(5+spacing)*scale - spacing*scale

def centered(y, s, scale=2, col=INK, bold=False):
    text((W-text_w(s, scale))//2, y, s, scale, col, bold)

def wrapped(x, y, s, chars, scale=2, col=INK, leading=20, bold=False, max_lines=9):
    lines = textwrap.wrap(s.upper(), chars)
    for i, ln in enumerate(lines[:max_lines]):
        text(x, y+i*leading, ln, scale, col, bold)
    return y + min(len(lines), max_lines)*leading

def card(x, y, w, h, kicker, head, body, source, accent, draw):
    rect(x, y, w, h, WHITE); rect(x, y, w, 6, accent)
    rect(x, y, 2, h, GREY); rect(x+w-2, y, 2, h, GREY); rect(x, y+h-2, w, 2, GREY)
    text(x+14, y+14, kicker, 2, accent, True)
    yy = wrapped(x+14, y+36, head, 15, 3, INK, 27, True, 2)
    draw(x+14, yy+4, w-28, 44)
    yy2 = wrapped(x+14, yy+54, body, 23, 2, INK, 19, False, 4)
    text(x+14, y+h-24, source, 2, RED, True)

# --- illustrations ---
def ill_city(x, y, w, h):
    rect(x, y, w, h, C(252, 222, 190)); circle(x+w-42, y+20, 15, GOLD)
    for i, bh in enumerate([22, 34, 20, 38, 26, 32, 22]):
        bx = x+8+i*38; rect(bx, y+h-bh, 30, bh, C(70, 62, 66))
        for wy in range(y+h-bh+6, y+h-6, 11): rect(bx+6, wy, 5, 5, GOLD); rect(bx+17, wy, 5, 5, GOLD)
    rect(x, y+h-4, w, 4, INK)

def ill_dam(x, y, w, h):
    rect(x, y, w, h, C(205, 228, 240))
    rect(x+18, y+6, w-36, 20, C(120, 125, 130))
    for i in range(6): rect(x+30+i*42, y+9, 20, 14, BLUE)
    for r in range(3):
        for i in range(9): line(x+8+i*30, y+34+r*5, x+24+i*30, y+31+r*5, BLUE, 3)

def ill_mine(x, y, w, h):
    rect(x, y, w, h, C(238, 220, 190))
    for a, b, c in [(x+6, x+80, x+150), (x+110, x+185, x+262)]:
        line(a, y+h-6, b, y+8, C(130, 95, 60), 5); line(b, y+8, c, y+h-6, C(130, 95, 60), 5)
    rect(x+w//2-16, y+h-26, 32, 22, INK); circle(x+w//2, y+h-26, 10, GOLD)

def ill_tanker(x, y, w, h):
    rect(x, y, w, h, C(198, 226, 238)); circle(x+34, y+18, 13, RED)
    rect(x+42, y+22, w-84, 12, C(50, 55, 65)); line(x+42, y+34, x+66, y+h-4, INK, 4)
    line(x+w-42, y+34, x+w-66, y+h-4, INK, 4); rect(x+w-86, y+8, 26, 16, WHITE)
    for i in range(8): line(x+8+i*34, y+h-6, x+24+i*34, y+h-11, BLUE, 3)

def ill_ballot(x, y, w, h):
    rect(x, y, w, h, C(220, 238, 220))
    rect(x+w//2-42, y+12, 84, 28, TEAL); rect(x+w//2-42, y+12, 84, 7, GOLD)
    circle(x+w//2, y+2, 11, WHITE); circle(x+w//2, y+2, 11, INK, False)
    for i, col in enumerate([RED, GOLD, BLUE]): circle(x+36+i*28, y+h-10, 8, col)

def ill_chart(x, y, w, h):
    rect(x, y, w, h, C(235, 232, 245)); line(x+18, y+8, x+18, y+h-8, INK, 3)
    line(x+18, y+h-8, x+w-14, y+h-8, INK, 3)
    pts = [(34, 10), (82, 16), (130, 13), (178, 26), (226, 34)]
    for (a, b), (c, d) in zip(pts, pts[1:]): line(x+a, y+b, x+c, y+d, RED, 4)
    for a, b in pts: circle(x+a, y+b, 5, RED)

def main():
    rect(0, 0, W, 10, RED)
    centered(24, "THE MONDAY WORLD", 7, INK, True)
    centered(86, "MONDAY 7 DECEMBER 2026  -  WORLD NEWS IN ONE PAGE", 3, RED, True)
    rect(36, 122, W-72, 4, INK); rect(36, 130, W-72, 2, INK)
    centered(140, "LATEST VERIFIED REPORTS FOR THE MONDAY EDITION - SOURCES DATED ON EACH STORY", 2, GREY, True)

    # Lead story, full width
    x, y, w, h = 36, 168, 952, 252
    rect(x, y, w, h, WHITE); rect(x, y, w, 8, RED)
    text(x+18, y+18, "LEAD STORY - GAZA", 2, RED, True)
    wrapped(x+18, y+42, "HAMAS CHIEF KILLED IN GAZA STRIKE", 26, 4, INK, 36, True, 2)
    wrapped(x+18, y+122, "Israel said Nafez Sabih, head of Hamas's armed wing, was killed in an overnight "
            "airstrike on Gaza City. He was the fifth commander to lead the military wing since the war began in 2023.", 52, 2, INK, 20, False, 5)
    text(x+18, y+h-28, "SOURCE: REUTERS - 6 DEC 2026", 2, RED, True)
    ill_city(x+650, y+42, 282, 150)
    text(x+650, y+200, "GAZA SKYLINE DRAWING", 2, GREY, True)

    cards = [
        ("UKRAINE", "12 DEAD IN KANIV STRIKES",
         "123 drones and missiles hit Kyiv and Kaniv dam. Road closed; no dam failure reported.",
         "REUTERS 6 DEC 2026", BLUE, ill_dam),
        ("PAKISTAN", "MINE SIEGE: 8 HOSTAGES DEAD",
         "Eight hostages died at the Balochistan mine, incl. 3 foreigners. Seven gunmen killed.",
         "XINHUA 6 DEC 2026", GOLD, ill_mine),
        ("HORMUZ", "TANKERS BURN NEAR HORMUZ",
         "Iran said five tankers caught fire. An Indian tanker was hit; 33 crew were safe.",
         "UKMTO 6 DEC 2026", TEAL, ill_tanker),
        ("THE GAMBIA", "MARBLE VOTE FOR PRESIDENT",
         "Barrow seeks a third term against six challengers. Voters drop marbles in drums.",
         "AP 6 DEC 2026", TEAL, ill_ballot),
        ("UNITED STATES", "JOBS FALL; SHUTDOWN NEARS",
         "Employers cut 6,000 jobs in Nov. Congress faces an 11 Dec funding deadline.",
         "REUTERS 6 DEC 2026", BLUE, ill_chart),
        ("ISRAEL POLITICS", "EISENKOT RACES DEADLINE",
         "Eisenkot must say if he can replace Netanyahu, or seek a 14-day extension.",
         "REUTERS 6 DEC 2026", RED, ill_city),
    ]
    # two rows of three
    cw, ch, gap = 304, 252, 20
    for i, (kick, head, body, src, acc, draw) in enumerate(cards):
        cx = 36 + (i % 3) * (cw + gap); cy = 436 + (i // 3) * (ch + 14)
        card(cx, cy, cw, ch, kick, head, body, src, acc, draw)

    rect(36, 986, W-72, 3, INK)
    centered(994, "ONE PAGE, ONE DAY: MONDAY 7 DECEMBER 2026 - ILLUSTRATIONS ARE DRAWINGS, NOT PHOTOS", 2, GREY, True)

    raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    with open(out, "wb") as fh: fh.write(png)
    print(out, len(png), W, H)

if __name__ == "__main__":
    main()
