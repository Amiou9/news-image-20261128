#!/usr/bin/env python3
"""Sum up Saturday 28 November 2026's world news in one image.

A newspaper front page, 1024x1024 PNG, drawn with Pillow (stdlib + PIL).
Deterministic: no network, no clock, no randomness -- two runs write the
same bytes. Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Usage: python3 main.py [A|B|C] [output.png]
  No arguments draws VERSION (the pick) to the output directory.
  Layout: masthead, then FOUR main stories at the top, each a BIG image
  card in a 2x2 grid; below them four supporting stories, each with its
  own image; an Also line and a Markets line at the foot. Everything is
  illustrated -- no text-only story block.
  The three versions share the layout and differ in which main story is
  visually first (top-left), in accent colour, and in the supporting mix:
    A: U.S. ship first (navy)
    B: Ukraine first (forest green)
    C: Netanyahu first (teal)
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

VERSION = "A"  # the pick; change to "B" or "C" to enter that version

W = H = 1024
M = 30  # outer margin

PAPER = (247, 242, 231)
INK = (25, 25, 25)
MUTED = (96, 88, 76)
RULE = (25, 25, 25)
WHITE = (255, 255, 255)

# One accent per version: panels, kickers, rules.
ACCENTS = {
    "A": {"deep": (30, 58, 95), "red": (163, 22, 33), "pale": (214, 226, 240)},
    "B": {"deep": (31, 77, 46), "red": (163, 22, 33), "pale": (216, 232, 219)},
    "C": {"deep": (15, 76, 76), "red": (163, 74, 31), "pale": (210, 231, 230)},
}

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def wrap(draw, text, fnt, width):
    """Wrap text to fit `width` pixels, using the font's real metrics."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def centered(draw, cx, y, lines, fnt, fill, leading=None):
    """Draw wrapped lines centered on cx; returns the y below the block."""
    lh = leading if leading is not None else int(fnt.size * 1.18)
    for line in lines:
        draw.text((cx - draw.textlength(line, font=fnt) / 2, y), line,
                  font=fnt, fill=fill)
        y += lh
    return y


def left(draw, x, y, lines, fnt, fill, leading=None):
    lh = leading if leading is not None else int(fnt.size * 1.22)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


# ---------------------------------------------------------------- stories
# Every fact below was reported on Saturday 28 November 2026 (Algenom,
# Reuters, OneTurn, The Hear, Horizon). Wording stays close to the reports:
# "says" where a claim is one side's, numbers as reported.

MAINS = [
    {"kicker": "GULF OF OMAN  ·  U.S.–IRAN", "scene": "ship",
     "headline": "U.S. DISABLES SHIP IT SAYS BREACHED IRAN BLOCKADE",
     "standfirst": "U.S. fired on the Pacific Archer over the Iran blockade."},
    {"kicker": "KHARKIV  ·  UKRAINE", "scene": "map",
     "headline": "UKRAINE RETAKES 14 TOWNS IN KHARKIV PUSH",
     "standfirst": "“Operation Bear Trap” retook 200 sq km and 14 settlements."},
    {"kicker": "JERUSALEM  ·  ISRAEL", "scene": "parliament",
     "headline": "NETANYAHU OFFERS EISENKOT FIRST TURN AS PM",
     "standfirst": "Caretaker PM would let his rival lead a unity government first."},
    {"kicker": "MYANMAR  ·  AFGHANISTAN", "scene": "blast",
     "headline": "AIRSTRIKES KILL DOZENS; SCHOOL BLAST KILLS 10",
     "standfirst": "About 20 die at a wedding; a blast beside a Kunar school kills 10."},
]

# Order of the four mains in the 2x2 grid, per version: the first listed
# sits top-left, visually first.
ORDER = {
    "A": [0, 1, 2, 3],
    "B": [1, 0, 2, 3],
    "C": [2, 0, 1, 3],
}

SUPPORT = {
    "A": [
        {"kicker": "RED SEA · SAUDI ARABIA", "icon": "missile",
         "head": "Houthis and Saudi trade missile attacks",
         "body": "Saudi says it intercepted missiles, including one aimed at Riyadh."},
        {"kicker": "CALIFORNIA · UNITED STATES", "icon": "quake",
         "head": "M5.0 quake off Southern California rattles L.A.",
         "body": "A shock off Manhattan Beach shatters glass at LAX; a jet aborts landing."},
        {"kicker": "UNITED STATES · MARKETS", "icon": "chart",
         "head": "Black Friday online spend hits $13.1bn",
         "body": "U.S. online spending rose 11% to a record; the S&P 500 rose 1.6%."},
        {"kicker": "GLOBAL · FOOD SECURITY", "icon": "wheat",
         "head": "UN: hunger to worsen in 16 hotspots",
         "body": "Agencies warn conflict and El Niño will deepen hunger in 16 hotspots."},
    ],
    "B": [
        {"kicker": "PERU · ECUADOR", "icon": "wave",
         "head": "El Niño floods hit Peru and Ecuador",
         "body": "Rains flood several cities; a helicopter crash kills eight in Peru."},
        {"kicker": "SPAIN · EUROPE", "icon": "columns",
         "head": "Spain votes Sunday, right leads polls",
         "body": "A snap election is called for Sunday, with the right ahead in polls."},
        {"kicker": "CALIFORNIA · UNITED STATES", "icon": "quake",
         "head": "M5.0 quake off Southern California rattles L.A.",
         "body": "A shock off Manhattan Beach shatters glass at LAX; a jet aborts landing."},
        {"kicker": "UNITED STATES · MARKETS", "icon": "chart",
         "head": "Black Friday online spend hits $13.1bn",
         "body": "U.S. online spending rose 11% to a record; the S&P 500 rose 1.6%."},
    ],
    "C": [
        {"kicker": "RED SEA · SAUDI ARABIA", "icon": "missile",
         "head": "Houthis and Saudi trade missile attacks",
         "body": "Saudi says it intercepted missiles, including one aimed at Riyadh."},
        {"kicker": "GLOBAL · FOOD SECURITY", "icon": "wheat",
         "head": "UN: hunger to worsen in 16 hotspots",
         "body": "Agencies warn conflict and El Niño will deepen hunger in 16 hotspots."},
        {"kicker": "TAIWAN · ASIA", "icon": "columns",
         "head": "Taiwan holds local elections, nuclear vote",
         "body": "Voters decide local races and whether to restart a nuclear plant."},
        {"kicker": "PERU · ECUADOR", "icon": "wave",
         "head": "El Niño floods hit Peru and Ecuador",
         "body": "Rains flood several cities; a helicopter crash kills eight in Peru."},
    ],
}

ALSO = {
    "A": "Also:  El Niño floods in Peru and Ecuador  ·  Spain votes Sunday  ·  Taiwan votes",
    "B": "Also:  Houthi–Saudi missile attacks  ·  UN hunger warning  ·  Taiwan votes",
    "C": "Also:  California M5.0 quake  ·  Black Friday $13.1bn  ·  Spain votes Sunday",
}

MARKETS = "Markets:  S&P 500 +1.6%  ·  Nasdaq +2.3%  ·  Brent $90.84  ·  Gold $3,668"


# ---------------------------------------------------------------- drawing
def draw_icon(d, cx, cy, kind, color, s=1.0):
    """A flat icon centred on (cx, cy), scaled by s (s=1 is ~34 px)."""
    c = color

    def X(v):
        return cx + v * s

    def Y(v):
        return cy + v * s

    def wd(w):
        return max(2, int(round(w * s)))

    if kind == "ship":
        d.polygon([(X(-12), Y(2)), (X(12), Y(2)), (X(8), Y(9)),
                   (X(-8), Y(9))], fill=c)
        d.rectangle([X(-3), Y(-9), X(5), Y(2)], fill=c)
        d.rectangle([X(6), Y(-6), X(8), Y(2)], fill=c)
    elif kind == "arrow":
        d.line([(X(-11), Y(8)), (X(8), Y(-8))], fill=c, width=wd(4))
        d.polygon([(X(11), Y(-9)), (X(11), Y(-1)), (X(3), Y(-9))], fill=c)
    elif kind == "columns":
        for i in (-9, -3, 3):
            d.rectangle([X(i), Y(-8), X(i + 3), Y(8)], fill=c)
        d.rectangle([X(-12), Y(-11), X(12), Y(-8)], fill=c)
        d.rectangle([X(-12), Y(8), X(12), Y(11)], fill=c)
    elif kind == "burst":
        pts = []
        for i in range(12):
            ang = i * math.pi / 6
            rr = 12 if i % 2 == 0 else 5
            pts.append((X(rr * math.cos(ang)), Y(rr * math.sin(ang))))
        d.polygon(pts, fill=c)
    elif kind == "chart":
        d.line([(X(-11), Y(8)), (X(-4), Y(1)), (X(2), Y(4)),
                (X(11), Y(-8))], fill=c, width=wd(3))
        d.polygon([(X(11), Y(-8)), (X(11), Y(-2)), (X(5), Y(-8))], fill=c)
    elif kind == "missile":
        d.polygon([(X(-2), Y(-12)), (X(4), Y(-4)), (X(2), Y(10)),
                   (X(-4), Y(10)), (X(-6), Y(-4))], fill=c)
        d.polygon([(X(-8), Y(6)), (X(-4), Y(2)), (X(-4), Y(10))], fill=c)
    elif kind == "quake":
        pts = [(X(-12), Y(0)), (X(-7), Y(-7)), (X(-3), Y(6)),
               (X(2), Y(-9)), (X(6), Y(4)), (X(12), Y(-2))]
        d.line(pts, fill=c, width=wd(3), joint="curve")
    elif kind == "wheat":
        d.line([(X(0), Y(11)), (X(0), Y(-11))], fill=c, width=wd(3))
        for dy in (-8, -3, 2):
            d.ellipse([X(-6), Y(dy - 3), X(-1), Y(dy + 3)], fill=c)
            d.ellipse([X(1), Y(dy - 3), X(6), Y(dy + 3)], fill=c)
    elif kind == "wave":
        for dy in (-5, 3):
            d.arc([X(-12), Y(dy - 5), X(12), Y(dy + 5)], 180, 360,
                  fill=c, width=wd(3))


def draw_scene(d, box, kind, deep, pale):
    """A main story's picture: a flat, bold scene scaled to `box`."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    d.rectangle(box, fill=deep)
    if kind == "ship":
        # Sky, sea, the blockade line, and the ship that crossed it.
        d.rectangle([x0, y0, x1, y0 + 0.42 * bh], fill=(52, 96, 140))
        for i in range(3):
            yy = y0 + (0.55 + 0.12 * i) * bh
            d.arc([x0 + (0.05 + (i % 2) * 0.08) * bw, yy,
                   x0 + (0.25 + (i % 2) * 0.08) * bw, yy + 0.10 * bh],
                  180, 360, fill=WHITE, width=3)
        for t in range(10):
            xx = x0 + (0.05 + t * 0.09) * bw
            d.line([(xx, y0 + 0.50 * bh), (xx + 0.05 * bw, y0 + 0.50 * bh)],
                   fill=(255, 214, 90), width=4)
        hx0, hx1 = x0 + 0.30 * bw, x0 + 0.72 * bw
        htop, hbot = y0 + 0.62 * bh, y0 + 0.90 * bh
        d.polygon([(hx0, htop), (hx1, htop),
                   (hx1 - 0.04 * bw, hbot), (hx0 + 0.04 * bw, hbot)],
                  fill=(20, 20, 20))
        d.rectangle([x0 + 0.38 * bw, htop - 0.20 * bh,
                     x0 + 0.56 * bw, htop], fill=(20, 20, 20))
        d.rectangle([x0 + 0.58 * bw, htop - 0.28 * bh,
                     x0 + 0.62 * bw, htop], fill=(163, 22, 33))
        for t in range(4):
            wx = x0 + (0.40 + t * 0.05) * bw
            d.rectangle([wx, htop - 0.14 * bh, wx + 0.02 * bw,
                         htop - 0.06 * bh], fill=(255, 214, 90))
        d.polygon([(x0 + 0.62 * bw, htop - 0.28 * bh),
                   (x0 + 0.68 * bw, htop - 0.22 * bh),
                   (x0 + 0.62 * bw, htop - 0.16 * bh)], fill=(163, 22, 33))
    elif kind == "map":
        # A landmass, a road, and the red advance arrow retaking ground.
        d.polygon([(x0 + 0.04 * bw, y0 + 0.20 * bh),
                   (x0 + 0.40 * bw, y0 + 0.08 * bh),
                   (x0 + 0.82 * bw, y0 + 0.18 * bh),
                   (x0 + 0.96 * bw, y0 + 0.55 * bh),
                   (x0 + 0.70 * bw, y0 + 0.88 * bh),
                   (x0 + 0.35 * bw, y0 + 0.92 * bh),
                   (x0 + 0.08 * bw, y0 + 0.62 * bh)], fill=(196, 178, 128))
        d.line([(x0 + 0.12 * bw, y0 + 0.60 * bh),
                (x0 + 0.85 * bw, y0 + 0.35 * bh)], fill=(90, 70, 40), width=4)
        d.line([(x0 + 0.15 * bw, y0 + 0.78 * bh),
                (x0 + 0.70 * bw, y0 + 0.45 * bh)], fill=(163, 22, 33), width=8)
        d.polygon([(x0 + 0.76 * bw, y0 + 0.42 * bh),
                   (x0 + 0.68 * bw, y0 + 0.38 * bh),
                   (x0 + 0.68 * bw, y0 + 0.52 * bh)], fill=(163, 22, 33))
        for fx, fy in ((0.30, 0.35), (0.48, 0.28), (0.62, 0.35), (0.72, 0.45)):
            cx, cy = x0 + fx * bw, y0 + fy * bh
            d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6],
                      fill=(255, 214, 90), outline=(25, 25, 25), width=2)
    elif kind == "parliament":
        # Dome, roof, columns, base, and two figures shaking hands.
        d.ellipse([x0 + 0.42 * bw, y0 + 0.06 * bh,
                   x0 + 0.58 * bw, y0 + 0.34 * bh], fill=(255, 214, 90))
        d.rectangle([x0 + 0.30 * bw, y0 + 0.34 * bh,
                     x0 + 0.70 * bw, y0 + 0.52 * bh], fill=(240, 234, 220))
        d.polygon([(x0 + 0.44 * bw, y0 + 0.20 * bh),
                   (x0 + 0.50 * bw, y0 + 0.34 * bh),
                   (x0 + 0.56 * bw, y0 + 0.20 * bh)], fill=(240, 234, 220))
        for i in range(5):
            cx = x0 + (0.33 + i * 0.085) * bw
            d.rectangle([cx, y0 + 0.52 * bh, cx + 0.035 * bw,
                         y0 + 0.80 * bh], fill=deep)
        d.rectangle([x0 + 0.28 * bw, y0 + 0.80 * bh,
                     x0 + 0.72 * bw, y0 + 0.86 * bh], fill=(25, 25, 25))
        for fx in (0.12, 0.88):
            cx = x0 + fx * bw
            d.ellipse([cx - 0.025 * bw, y0 + 0.48 * bh,
                       cx + 0.025 * bw, y0 + 0.62 * bh], fill=WHITE)
            d.polygon([(cx - 0.035 * bw, y0 + 0.62 * bh),
                       (cx + 0.035 * bw, y0 + 0.62 * bh),
                       (cx + 0.02 * bw, y0 + 0.86 * bh),
                       (cx - 0.02 * bw, y0 + 0.86 * bh)], fill=WHITE)
        d.line([(x0 + 0.155 * bw, y0 + 0.72 * bh),
                (x0 + 0.845 * bw, y0 + 0.72 * bh)], fill=(255, 214, 90),
               width=4)
    elif kind == "blast":
        # A dark warm sky, a venue, and the explosion over it.
        d.rectangle(box, fill=(74, 24, 18))
        d.rectangle([x0 + 0.08 * bw, y0 + 0.55 * bh,
                     x0 + 0.92 * bw, y0 + 0.92 * bh], fill=(210, 196, 170))
        d.rectangle([x0 + 0.08 * bw, y0 + 0.50 * bh,
                     x0 + 0.92 * bw, y0 + 0.55 * bh], fill=(25, 25, 25))
        for i in range(6):
            wx = x0 + (0.14 + i * 0.13) * bw
            d.rectangle([wx, y0 + 0.62 * bh, wx + 0.06 * bw,
                         y0 + 0.74 * bh], fill=(60, 50, 40))
        cx, cy = x0 + 0.50 * bw, y0 + 0.38 * bh
        pts = []
        for i in range(16):
            ang = i * math.pi / 8
            rr = 0.30 * bh if i % 2 == 0 else 0.13 * bh
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=(255, 140, 0))
        pts2 = []
        for i in range(12):
            ang = i * math.pi / 6
            rr = 0.16 * bh if i % 2 == 0 else 0.07 * bh
            pts2.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts2, fill=(255, 214, 90))
        for fx, fy, fr in ((0.30, 0.22, 0.06), (0.68, 0.18, 0.08),
                           (0.78, 0.30, 0.05)):
            d.ellipse([x0 + fx * bw - fr * bw, y0 + fy * bh - fr * bh,
                       x0 + fx * bw + fr * bw, y0 + fy * bh + fr * bh],
                      fill=(120, 110, 100))


def draw_mini(d, box, kind, deep, pale):
    """A supporting story's picture: a deep panel with a big icon medallion."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=deep)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = min(x1 - x0, y1 - y0) * 0.36
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=pale)
    draw_icon(d, cx, cy, kind, deep, s=2.6)


def build(version):
    acc = ACCENTS[version]
    deep, red, pale = acc["deep"], acc["red"], acc["pale"]
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    f_mast = font(SERIF_B, 66)
    f_date = font(SANS_B, 21)
    f_sub = font(SANS, 16)
    f_kick = font(SANS_B, 14)
    f_head = font(SERIF_B, 26)
    f_stand = font(SANS, 13)
    f_skick = font(SANS_B, 13)
    f_shead = font(SERIF_B, 22)
    f_sbody = font(SANS, 14)
    f_foot = font(SANS, 15)
    f_mark = font(SANS_B, 15)

    # ---- masthead
    d.text((W / 2 - d.textlength("THE WORLD", font=f_mast) / 2, 24),
           "THE WORLD", font=f_mast, fill=INK)
    d.text((W / 2 - d.textlength("SATURDAY, 28 NOVEMBER 2026", font=f_date) / 2, 102),
           "SATURDAY, 28 NOVEMBER 2026", font=f_date, fill=red)
    sub = "ONE DAY'S WORLD NEWS IN ONE IMAGE"
    d.text((W / 2 - d.textlength(sub, font=f_sub) / 2, 130), sub,
           font=f_sub, fill=MUTED)
    d.line([(M, 158), (W - M, 158)], fill=RULE, width=3)
    d.line([(M, 164), (W - M, 164)], fill=RULE, width=1)

    # ---- four main stories: 2x2 grid of big image cards
    grid_top = 176
    card_w = (W - 2 * M - 16) // 2  # 474
    card_h = 232
    row_gap = 12
    img_h = 130
    order = ORDER[version]
    for i, mi in enumerate(order):
        st = MAINS[mi]
        cx0 = M + (i % 2) * (card_w + 16)
        cy0 = grid_top + (i // 2) * (card_h + row_gap)
        draw_scene(d, (cx0, cy0, cx0 + card_w, cy0 + img_h),
                   st["scene"], deep, pale)
        y = cy0 + img_h + 6
        d.text((cx0, y), st["kicker"], font=f_kick, fill=red)
        y += 19
        hlines = wrap(d, st["headline"], f_head, card_w)
        y = left(d, cx0, y, hlines, f_head, INK, leading=28)
        y += 3
        slines = wrap(d, st["standfirst"], f_stand, card_w)
        left(d, cx0, y, slines, f_stand, MUTED, leading=16)

    # ---- supporting stories: 2x2, each with its own image
    sup_rule = grid_top + 2 * card_h + row_gap + 12
    d.line([(M, sup_rule), (W - M, sup_rule)], fill=RULE, width=2)
    sup_top = sup_rule + 12
    cell_w = (W - 2 * M - 16) // 2  # 474
    cell_h = 132
    cell_gap = 12
    for i, st in enumerate(SUPPORT[version]):
        cx0 = M + (i % 2) * (cell_w + 16)
        cy0 = sup_top + (i // 2) * (cell_h + cell_gap)
        iw = 120
        draw_mini(d, (cx0, cy0, cx0 + iw, cy0 + cell_h),
                  st["icon"], deep, pale)
        tx = cx0 + iw + 12
        tw = cell_w - iw - 12
        y = cy0 + 2
        d.text((tx, y), st["kicker"], font=f_skick, fill=red)
        y += 19
        hlines = wrap(d, st["head"], f_shead, tw)
        y = left(d, tx, y, hlines, f_shead, INK, leading=25)
        y += 3
        blines = wrap(d, st["body"], f_sbody, tw)
        left(d, tx, y, blines, f_sbody, MUTED, leading=18)

    # ---- footer
    y = sup_top + 2 * cell_h + cell_gap + 10
    d.line([(M, y), (W - M, y)], fill=RULE, width=2)
    y += 10
    alines = wrap(d, ALSO[version], f_foot, W - 2 * M)
    y = left(d, M, y, alines, f_foot, INK, leading=19)
    y += 2
    d.text((M, y), MARKETS, font=f_mark, fill=deep)
    d.text((W - M - d.textlength("28 NOVEMBER 2026", font=f_mark), y),
           "28 NOVEMBER 2026", font=f_mark, fill=red)
    return img


def main():
    version = VERSION
    out = None
    if len(sys.argv) > 1 and sys.argv[1] in ("A", "B", "C"):
        version = sys.argv[1]
    if len(sys.argv) > 2:
        out = sys.argv[2]
    env_v = os.environ.get("NEWS_VERSION")
    if env_v in ("A", "B", "C"):
        version = env_v
    if out is None:
        out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"),
                           "entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img = build(version)
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} ({os.path.getsize(out)} bytes, {img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
