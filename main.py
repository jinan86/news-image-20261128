#!/usr/bin/env python3
"""The World Today -- one day's world news in one image.

Draws a newspaper front page for Saturday, 28 November 2026, using only
the Python standard library. No network, no randomness, no time dependence:
two runs write byte-identical PNGs.

Stories (all reported on Saturday 28 November 2026, sources in footer):
  * Myanmar military airstrikes kill dozens, incl. a school and a wedding
  * Netanyahu offers a unity deal to rival Eisenkot
  * Two MSF staff killed in an Israeli strike on a Gaza clinic
  * Blast at an explosives depot in Afghanistan kills 10 students
  * Iran's rial falls to a record low near 3,000,000 to the dollar
  * OpenAI counter-sues Apple over trade secrets
  * Also today: Spain votes Sunday; 14 dead on a migrant boat off the
    Canary Islands; smaller crowds at French marches; Albania protest
    turns violent; Falklands oil drilling goes ahead; Trump-linked
    crypto token halves overnight; Greece rescues 41 migrants;
    Peru helicopter crash kills 8.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (163, 22, 33)
BLUE = (29, 53, 87)
GREY = (110, 105, 95)
LIGHT = (232, 226, 214)
SKY = (214, 228, 235)
SUN = (214, 122, 54)
SMOKE = (150, 148, 142)
DARKSMOKE = (105, 102, 96)
GREEN = (46, 94, 64)
GOLD = (176, 141, 58)

# ------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, "#" = on. Uppercase + digits + punctuation.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10011", "10101", "11001", "10001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00010", "00100", "00100", "00100"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "00000", "01100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "01000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00001", "00010", "00100", "01000", "10000", "10000"),
    "&": ("01110", "10001", "10100", "01000", "10101", "10010", "01101"),
    "%": ("10001", "10010", "00010", "00100", "01000", "01001", "10001"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10111", "10000", "01110"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "01010", "00100", "11111", "00100", "01010", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "~": ("00000", "00000", "01101", "10110", "00000", "00000", "00000"),
    "^": ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "{": ("00110", "01000", "01000", "11100", "01000", "01000", "00110"),
    "}": ("01100", "00010", "00010", "00111", "00010", "00010", "01100"),
    "•": ("00000", "00000", "01110", "01110", "01110", "00000", "00000"),
}
# Map look-alikes to glyphs we have.
ALIASES = {"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-",
           "…": ".", "·": "•", "×": "x", "’": "'", "é": "E", "è": "E"}


def glyph(ch):
    ch = ALIASES.get(ch, ch)
    return FONT.get(ch.upper(), FONT["?"])


# -------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def disc(self, cx, cy, r, c):
        self.circle(cx, cy, r, c)

    def ring(self, cx, cy, r, c, t=2):
        for k in range(t):
            rr = r - k
            for yy in range(cy - rr, cy + rr + 1):
                dx = int((rr * rr - (yy - cy) ** 2) ** 0.5)
                self.set(cx - dx, yy, c)
                self.set(cx + dx, yy, c)
            for xx in range(cx - rr, cx + rr + 1):
                dy = int((rr * rr - (xx - cx) ** 2) ** 0.5)
                self.set(xx, cy - dy, c)
                self.set(xx, cy + dy, c)

    def poly(self, pts, c):
        # Even-odd scanline fill for a simple polygon.
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.rect(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), 1, c)

    # ---------------------------------------------------------- text
    def text(self, x, y, s, scale, c, align="l"):
        s = str(s)
        wdt = self.text_w(s, scale)
        if align == "c":
            x -= wdt // 2
        elif align == "r":
            x -= wdt
        cx = x
        for ch in s:
            g = glyph(ch)
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == "1":
                        self.rect(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return x + wdt

    @staticmethod
    def text_w(s, scale):
        return len(str(s)) * 6 * scale - scale

    def wrap(self, s, max_w, scale):
        """Word-wrap to lines fitting max_w pixels at scale."""
        words = str(s).split()
        lines, cur = [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, max_w, scale, c, leading=None):
        lh = leading if leading is not None else 9 * scale
        for line in self.wrap(s, max_w, scale):
            self.text(x, y, line, scale, c)
            y += lh
        return y


# -------------------------------------------------------------- PNG out
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# -------------------------------------------------------------- layout
M = 30            # outer margin
CW = W - 2 * M    # content width


def kicker(cv, x, y, s, c=RED):
    cv.text(x, y, s, 2, c)
    return y + 16


def headline(cv, x, y, s, max_w, scale, c=INK, leading=None):
    lh = leading if leading is not None else 9 * scale
    for line in cv.wrap(s, max_w, scale):
        cv.text(x, y, line, scale, c)
        y += lh
    return y


def draw(cv):
    cv.rect(0, 0, W, H, PAPER)
    # double top rule
    cv.hline(M, 14, CW, INK, 3)
    cv.hline(M, 20, CW, INK, 1)

    # ---- masthead
    cv.text(W // 2, 34, "THE WORLD TODAY", 7, INK, align="c")
    cv.text(M, 96, "VOL. I -- NO. 332", 2, GREY)
    cv.text(W - M, 96, "ONE DAY, ONE PAGE", 2, GREY, align="r")
    cv.hline(M, 116, CW, INK, 1)
    # date line -- the day this page sums up
    cv.text(W // 2, 126, "SATURDAY, 28 NOVEMBER 2026", 3, RED, align="c")
    cv.text(W // 2, 148, "THE WORLD'S NEWS OF THE DAY, IN ONE PAGE", 2,
            GREY, align="c")
    cv.hline(M, 168, CW, INK, 3)
    cv.hline(M, 173, CW, INK, 1)

    # ---- lead story (left, wide) + Israel column (right)
    lx, lw = M, 540
    rx = M + lw + 20
    rw = W - M - rx

    y = kicker(cv, lx, 190, "LEAD STORY -- MYANMAR")
    y = headline(cv, lx, y, "DOZENS KILLED AS JETS HIT SCHOOL AND WEDDING",
                 lw, 4, leading=32)
    y += 6
    y = cv.para(lx, y,
                "At least 30 people, among them schoolchildren and an infant, "
                "were killed when a jet struck a school and monastery in "
                "Sinbaungwe on Thursday, officials said on Saturday. A second "
                "strike hit a wedding.",
                lw, 2, INK, leading=16)
    y += 8

    # lead illustration: village school under a smoky sky
    ix, iy, iw, ih = lx, y, lw, 100
    cv.rect(ix, iy, iw, ih, SKY)
    cv.disc(ix + 470, iy + 22, 18, SUN)                 # low sun
    cv.ring(ix + 470, iy + 22, 21, SUN, 2)
    for cx, r, col in ((130, 24, SMOKE), (160, 18, DARKSMOKE),
                       (190, 21, SMOKE), (380, 21, DARKSMOKE),
                       (408, 15, SMOKE)):
        cv.disc(ix + cx, iy + 30, r, col)               # smoke columns
    cv.rect(ix, iy + 72, iw, ih - 72, (196, 178, 138))  # ground
    cv.poly([(ix + 50, iy + 72), (ix + 130, iy + 48),
             (ix + 210, iy + 72)], RED)                 # school roof
    cv.rect(ix + 56, iy + 72, 148, 28, (240, 228, 200))  # school walls
    cv.rect(ix + 78, iy + 78, 20, 14, BLUE)             # windows
    cv.rect(ix + 116, iy + 78, 20, 14, BLUE)
    cv.rect(ix + 154, iy + 78, 20, 14, BLUE)
    cv.rect(ix + 116, iy + 86, 18, 14, INK)             # door
    cv.poly([(ix + 330, iy + 72), (ix + 380, iy + 54),
             (ix + 430, iy + 72)], GREEN)               # monastery roof
    cv.rect(ix + 336, iy + 72, 88, 28, (240, 228, 200))
    cv.rect(ix + 366, iy + 78, 20, 16, GOLD)
    cv.vline(ix + 260, iy + 26, 46, INK, 2)             # flagpole
    cv.poly([(ix + 260, iy + 26), (ix + 290, iy + 32),
             (ix + 260, iy + 38)], RED)                 # flag
    y = iy + ih + 4
    cv.text(ix, y, "A SCHOOL AND MONASTERY IN SINBAUNGWE, HIT ON THURSDAY",
            1, INK)
    y += 12
    cv.hline(lx, y, lw, INK, 1)
    y += 8
    # under-lead: two short items
    y = kicker(cv, lx, y, "ALSO IN MYANMAR", GREY)
    y = cv.para(lx, y,
                "Among the deadliest strikes on civilians in the civil war; "
                "the toll may rise.",
                lw, 2, INK, leading=16)
    lead_bottom = y

    # ---- right column: Israel + Gaza
    y = kicker(cv, rx, 190, "ISRAEL")
    y = headline(cv, rx, y, "NETANYAHU OFFERS UNITY DEAL TO RIVAL EISENKOT",
                 rw, 3, leading=24)
    y += 4
    y = cv.para(rx, y,
                "After an inconclusive election on 27 October, Netanyahu said "
                "on Saturday he would serve second in a rotation led first by "
                "ex-chief Gadi Eisenkot.",
                rw, 2, INK, leading=16)
    y += 8
    cv.hline(rx, y, rw, INK, 1)
    y += 8
    y = kicker(cv, rx, y, "GAZA")
    y = headline(cv, rx, y, "TWO MSF STAFF KILLED IN STRIKE ON GAZA CLINIC",
                 rw, 3, leading=24)
    y += 4
    y = cv.para(rx, y,
                "Two MSF staff were killed when an Israeli strike hit a "
                "medical clinic in Gaza, the aid group said.",
                rw, 2, INK, leading=16)
    y += 8
    cv.hline(rx, y, rw, INK, 1)
    y += 8
    y = kicker(cv, rx, y, "UKRAINE")
    y = headline(cv, rx, y, "ZELENSKY: TRUMP-PUTIN FRIENDSHIP 'STRANGE'",
                 rw, 3, leading=24)
    y += 4
    y = cv.para(rx, y,
                "Zelensky criticised the 'strange' Trump-Putin friendship in "
                "a BBC interview on Saturday.",
                rw, 2, INK, leading=16)
    right_bottom = y

    # ---- middle band: three columns
    band_y = max(lead_bottom, right_bottom) + 12
    cv.hline(M, band_y, CW, INK, 3)
    cv.hline(M, band_y + 5, CW, INK, 1)
    by = band_y + 16
    colw = (CW - 48) // 3
    cols = [
        ("AFGHANISTAN", "DEADLY BLAST KILLS 10 STUDENTS",
         "An explosives depot blast killed 10 students and injured over "
         "100, officials said."),
        ("IRAN", "RIAL HITS RECORD LOW",
         "Iran's currency fell to a record low near 3 million rials to "
         "the dollar."),
        ("TECH", "OPENAI COUNTER-SUES APPLE",
         "The ChatGPT-maker sued Apple, alleging trade secrets stolen via "
         "an ex-employee."),
    ]
    bottom = by
    for i, (kick, head, body) in enumerate(cols):
        cx = M + i * (colw + 24)
        yy = kicker(cv, cx, by, kick)
        yy = headline(cv, cx, yy, head, colw, 3, leading=24)
        yy += 4
        yy = cv.para(cx, yy, body, colw, 2, INK, leading=16)
        bottom = max(bottom, yy)
        if i < 2:
            cv.vline(cx + colw + 12, by, bottom - by, GREY, 1)

    # ---- Also Today strip
    ay = bottom + 14
    cv.hline(M, ay, CW, INK, 3)
    cv.hline(M, ay + 5, CW, INK, 1)
    ay += 16
    cv.text(M, ay, "ALSO TODAY", 3, RED)
    cv.text(W - M, ay, "28 NOVEMBER 2026", 2, GREY, align="r")
    ay += 24
    items = [
        ("SPAIN", "VOTES SUNDAY; RIGHT AHEAD"),
        ("CANARIES", "14 DEAD ON MIGRANT BOAT"),
        ("FRANCE", "MARCHES DRAW SMALLER CROWDS"),
        ("ALBANIA", "STUDENT PROTEST VIOLENT"),
        ("FALKLANDS", "OIL DRILLING GOES AHEAD"),
        ("CRYPTO", "TRUMP-LINKED TOKEN HALVES"),
        ("GREECE", "41 MIGRANTS RESCUED OFF CRETE"),
        ("PERU", "HELICOPTER CRASH KILLS EIGHT"),
    ]
    half = (CW - 24) // 2
    iy2 = ay
    for i, (tag, txt) in enumerate(items):
        col = i % 2
        row = i // 2
        x = M + col * (half + 24)
        yy = ay + row * 24
        cv.disc(x + 5, yy + 5, 4, RED)
        cv.text(x + 16, yy, tag + " -- " + txt, 2, INK)
        iy2 = max(iy2, yy + 20)
    ay = iy2 + 6

    # ---- footer
    cv.hline(M, ay, CW, INK, 1)
    ay += 10
    cv.text(W // 2, ay, "SOURCES: REUTERS, BBC -- 28 NOVEMBER 2026 "
            "-- THE WORLD TODAY", 2, GREY, align="c")

    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    cv = draw(Canvas(W, H, PAPER))
    n = write_png(cv, path)
    print(f"wrote {path} ({n} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
