#!/usr/bin/env python3
"""Sum up Saturday 28 November 2026's world news in one image.

A newspaper front page, 1024x1024 PNG, drawn with Pillow (stdlib + PIL).
Deterministic: no network, no clock, no randomness -- two runs write the
same bytes. Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Usage: python3 main.py [A|B|C] [output.png]
  No arguments draws VERSION (the pick) to the output directory.
  The three versions share one layout -- the MAIN news at the TOP and BIG,
  supporting stories below -- and differ in which story leads:
    A: U.S. disables a ship it says breached the Iran blockade (Gulf of Oman)
    B: Ukraine's "Operation Bear Trap" retakes 14 settlements in Kharkiv
    C: Netanyahu offers Eisenkot first turn as premier in a unity government
"""

import os
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

VERSION = "A"  # the pick; change to "B" or "C" to enter that version

W = H = 1024
M = 30  # outer margin

PAPER = (247, 242, 231)
INK = (25, 25, 25)
MUTED = (96, 88, 76)
RULE = (25, 25, 25)
WHITE = (255, 255, 255)

# One accent per version: lead panel, kickers, rules.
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

LEADS = {
    "A": {
        "kicker": "GULF OF OMAN  ·  U.S.–IRAN",
        "headline": "U.S. DISABLES SHIP IT SAYS BREACHED IRAN BLOCKADE",
        "standfirst": "The U.S. military fired on the Palau-flagged Pacific Archer in the "
                      "Gulf of Oman, saying it tried to run its blockade of Iranian ports.",
        "scene": "ship",
    },
    "B": {
        "kicker": "KHARKIV  ·  UKRAINE",
        "headline": "UKRAINE RETAKES 14 TOWNS IN KHARKIV COUNTER-OFFENSIVE",
        "standfirst": "Kyiv says “Operation Bear Trap” retook about 200 sq km and 14 "
                      "settlements; Moscow says it downed 1,246 drones overnight.",
        "scene": "map",
    },
    "C": {
        "kicker": "JERUSALEM  ·  ISRAEL",
        "headline": "NETANYAHU OFFERS EISENKOT FIRST TURN AS PREMIER",
        "standfirst": "Israel’s caretaker PM says he would let rival Gadi Eisenkot lead a "
                      "unity government first, as Eisenkot advances coalition talks.",
        "scene": "parliament",
    },
}

SUPPORT = {
    "A": [
        {"kicker": "KHARKIV · UKRAINE", "icon": "arrow",
         "head": "Ukraine retakes 14 towns in Kharkiv push",
         "body": "Kyiv says “Operation Bear Trap” retook about 200 sq km and 14 settlements; "
                 "Russia says it downed 1,246 drones overnight."},
        {"kicker": "JERUSALEM · ISRAEL", "icon": "columns",
         "head": "Netanyahu offers Eisenkot first turn as premier",
         "body": "The caretaker PM says he would let rival Gadi Eisenkot lead a unity "
                 "government first."},
        {"kicker": "MYANMAR · AFGHANISTAN", "icon": "burst",
         "head": "Airstrikes kill dozens; 10 pupils die in Afghan blast",
         "body": "About 20 die at a wedding venue in Myanmar; a blast beside a school in "
                 "Kunar kills 10 children and wounds 110."},
        {"kicker": "UNITED STATES · MARKETS", "icon": "chart",
         "head": "Black Friday online spend hits $13.1bn",
         "body": "U.S. online spending rose 11% to a record; markets rallied, with the "
                 "S&P 500 up 1.6%."},
    ],
    "B": [
        {"kicker": "GULF OF OMAN · U.S.–IRAN", "icon": "ship",
         "head": "U.S. disables ship it says breached Iran blockade",
         "body": "The U.S. military fired on the Palau-flagged Pacific Archer, saying it "
                 "tried to run its blockade of Iranian ports."},
        {"kicker": "RED SEA · SAUDI ARABIA", "icon": "missile",
         "head": "Houthis and Saudi trade missile attacks",
         "body": "Saudi says it intercepted missiles, including one aimed at Riyadh; the "
                 "Houthis claim hits on an airport, a refinery and power stations."},
        {"kicker": "CALIFORNIA · UNITED STATES", "icon": "quake",
         "head": "M5.0 quake off Southern California rattles L.A.",
         "body": "A magnitude-5.0 shock off Manhattan Beach shatters glass at LAX and "
                 "forces a Delta jet to abort landing."},
        {"kicker": "GLOBAL · FOOD SECURITY", "icon": "wheat",
         "head": "UN: hunger to worsen in 16 hotspots",
         "body": "Agencies warn conflict and El Niño will deepen hunger in 16 hotspots "
                 "around the world."},
    ],
    "C": [
        {"kicker": "GULF OF OMAN · U.S.–IRAN", "icon": "ship",
         "head": "U.S. disables ship it says breached Iran blockade",
         "body": "The U.S. military fired on the Palau-flagged Pacific Archer, saying it "
                 "tried to run its blockade of Iranian ports."},
        {"kicker": "KHARKIV · UKRAINE", "icon": "arrow",
         "head": "Ukraine retakes 14 towns in Kharkiv push",
         "body": "Kyiv says “Operation Bear Trap” retook about 200 sq km and 14 settlements; "
                 "Russia says it downed 1,246 drones overnight."},
        {"kicker": "MYANMAR · CONFLICT", "icon": "burst",
         "head": "Myanmar airstrike hits wedding, killing about 20",
         "body": "Military jets kill dozens of civilians over several days, witnesses say; "
                 "about 20 die at a wedding venue in the north-east."},
        {"kicker": "PERU · ECUADOR", "icon": "wave",
         "head": "El Niño floods hit Peru and Ecuador",
         "body": "Rains flood several cities; a military helicopter crash kills eight in Peru."},
    ],
}

ALSO = {
    "A": "Also:  Houthi–Saudi missile attacks  ·  California M5.0 quake  ·  UN hunger warning  ·  Spain votes Sunday",
    "B": "Also:  Netanyahu–Eisenkot unity offer  ·  Myanmar wedding strike  ·  Black Friday $13.1bn  ·  Taiwan votes",
    "C": "Also:  Houthi–Saudi attacks  ·  Afghan school blast  ·  Taiwan votes  ·  Black Friday $13.1bn",
}

MARKETS = "Markets:  S&P 500 +1.6%  ·  Nasdaq +2.3%  ·  Brent $90.84  ·  Gold $3,668"


# ---------------------------------------------------------------- drawing
def draw_icon(d, cx, cy, kind, color, r=17):
    """A small flat icon in a circle: the story's subject at a glance."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    c = WHITE
    if kind == "ship":
        d.polygon([(cx - 12, cy + 2), (cx + 12, cy + 2), (cx + 8, cy + 9),
                   (cx - 8, cy + 9)], fill=c)
        d.rectangle([cx - 3, cy - 9, cx + 5, cy + 2], fill=c)
        d.rectangle([cx + 6, cy - 6, cx + 8, cy + 2], fill=c)
    elif kind == "arrow":
        d.line([(cx - 11, cy + 8), (cx + 8, cy - 8)], fill=c, width=4)
        d.polygon([(cx + 11, cy - 9), (cx + 11, cy - 1), (cx + 3, cy - 9)],
                  fill=c)
    elif kind == "columns":
        for i in (-9, -3, 3):
            d.rectangle([cx + i, cy - 8, cx + i + 3, cy + 8], fill=c)
        d.rectangle([cx - 12, cy - 11, cx + 12, cy - 8], fill=c)
        d.rectangle([cx - 12, cy + 8, cx + 12, cy + 11], fill=c)
    elif kind == "burst":
        pts = []
        for i in range(12):
            ang = i * 3.14159 / 6
            rr = 12 if i % 2 == 0 else 5
            pts.append((cx + rr * __import__("math").cos(ang),
                        cy + rr * __import__("math").sin(ang)))
        d.polygon(pts, fill=c)
    elif kind == "chart":
        d.line([(cx - 11, cy + 8), (cx - 4, cy + 1), (cx + 2, cy + 4),
                (cx + 11, cy - 8)], fill=c, width=3)
        d.polygon([(cx + 11, cy - 8), (cx + 11, cy - 2), (cx + 5, cy - 8)],
                  fill=c)
    elif kind == "missile":
        d.polygon([(cx - 2, cy - 12), (cx + 4, cy - 4), (cx + 2, cy + 10),
                   (cx - 4, cy + 10), (cx - 6, cy - 4)], fill=c)
        d.polygon([(cx - 8, cy + 6), (cx - 4, cy + 2), (cx - 4, cy + 10)],
                  fill=c)
    elif kind == "quake":
        pts = [(cx - 12, cy), (cx - 7, cy - 7), (cx - 3, cy + 6),
               (cx + 2, cy - 9), (cx + 6, cy + 4), (cx + 12, cy - 2)]
        d.line(pts, fill=c, width=3, joint="curve")
    elif kind == "wheat":
        d.line([(cx, cy + 11), (cx, cy - 11)], fill=c, width=3)
        for dy in (-8, -3, 2):
            d.ellipse([cx - 6, cy + dy - 3, cx - 1, cy + dy + 3], fill=c)
            d.ellipse([cx + 1, cy + dy - 3, cx + 6, cy + dy + 3], fill=c)
    elif kind == "wave":
        for dy in (-5, 3):
            d.arc([cx - 12, cy + dy - 5, cx + 12, cy + dy + 5], 180, 360,
                  fill=c, width=3)


def draw_scene(d, box, kind, deep, pale):
    """The lead story's picture: a flat, bold scene in a coloured panel."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=deep)
    if kind == "ship":
        # Sea, waves, a ship, and the blockade line it crossed.
        d.rectangle([x0, y0, x1, y0 + (y1 - y0) * 0.45], fill=(52, 96, 140))
        for i, yy in enumerate(range(y0 + 55, y1 - 12, 26)):
            d.arc([x0 + 20 + (i % 2) * 40, yy, x0 + 90 + (i % 2) * 40, yy + 18],
                  180, 360, fill=WHITE, width=3)
        # Blockade: dashed line across the water.
        for xx in range(x0 + 30, x1 - 30, 26):
            d.line([(xx, y0 + 96), (xx + 14, y0 + 96)], fill=(255, 214, 90),
                   width=4)
        # Ship.
        hx, hy = x0 + 300, y0 + 78
        d.polygon([(hx, hy), (hx + 330, hy), (hx + 300, hy + 42),
                   (hx + 30, hy + 42)], fill=(20, 20, 20))
        d.rectangle([hx + 60, hy - 34, hx + 210, hy], fill=(20, 20, 20))
        d.rectangle([hx + 230, hy - 52, hx + 252, hy], fill=(163, 22, 33))
        d.rectangle([hx + 90, hy - 52, hx + 110, hy - 34], fill=WHITE)
        for wx in range(hx + 70, hx + 200, 26):
            d.rectangle([wx, hy - 24, wx + 12, hy - 12], fill=(255, 214, 90))
        d.polygon([(hx + 252, hy - 52), (hx + 282, hy - 44),
                   (hx + 252, hy - 36)], fill=(163, 22, 33))
    elif kind == "map":
        # A landmass, a road, and the advance arrow retaking ground.
        d.rectangle([x0, y0, x1, y0 + (y1 - y0) * 0.5], fill=(122, 158, 110))
        d.polygon([(x0 + 60, y0 + 30), (x0 + 420, y0 + 18), (x0 + 760, y0 + 40),
                   (x0 + 900, y0 + 90), (x0 + 700, y0 + 118), (x0 + 380, y0 + 128),
                   (x0 + 120, y0 + 108)], fill=(196, 178, 128))
        d.line([(x0 + 120, y0 + 96), (x0 + 640, y0 + 66)], fill=(90, 70, 40),
               width=5)
        # Advance arrow.
        d.line([(x0 + 180, y0 + 128), (x0 + 560, y0 + 96)], fill=(163, 22, 33),
               width=10)
        d.polygon([(x0 + 620, y0 + 90), (x0 + 560, y0 + 66), (x0 + 560, y0 + 114)],
                  fill=(163, 22, 33))
        # Retaken towns as stars.
        for tx, ty in ((260, 84), (420, 74), (560, 86), (700, 96)):
            d.ellipse([x0 + tx - 7, y0 + ty - 7, x0 + tx + 7, y0 + ty + 7],
                      fill=(255, 214, 90), outline=(25, 25, 25), width=2)
    elif kind == "parliament":
        # A parliament front, two figures meeting, and a unity ribbon.
        # Scaled to the panel: dome, roof, columns, base, figures, handshake.
        d.rectangle([x0, y0, x1, y1], fill=deep)
        d.ellipse([x0 + 420, y0 + 6, x0 + 544, y0 + 44], fill=(255, 214, 90))
        d.rectangle([x0 + 300, y0 + 48, x0 + 664, y0 + 112], fill=(240, 234, 220))
        d.polygon([(x0 + 420, y0 + 22), (x0 + 482, y0 + 48), (x0 + 544, y0 + 22)],
                  fill=(240, 234, 220))
        for cx in range(x0 + 330, x0 + 650, 56):
            d.rectangle([cx, y0 + 56, cx + 22, y0 + 106], fill=deep)
        d.rectangle([x0 + 280, y0 + 106, x0 + 684, y0 + 114], fill=(25, 25, 25))
        # Two figures shaking hands.
        for fx in (x0 + 180, x0 + 740):
            d.ellipse([fx - 14, y0 + 64, fx + 14, y0 + 88], fill=WHITE)
            d.polygon([(fx - 20, y0 + 88), (fx + 20, y0 + 88),
                       (fx + 12, y0 + 114), (fx - 12, y0 + 114)], fill=WHITE)
        d.line([(x0 + 202, y0 + 100), (x0 + 738, y0 + 100)], fill=(255, 214, 90),
               width=5)


def build(version):
    acc = ACCENTS[version]
    deep, red, pale = acc["deep"], acc["red"], acc["pale"]
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    f_mast = font(SERIF_B, 66)
    f_date = font(SANS_B, 21)
    f_sub = font(SANS, 16)
    f_kick = font(SANS_B, 19)
    f_head = font(SERIF_B, 56)
    f_stand = font(SANS, 22)
    f_skick = font(SANS_B, 15)
    f_shead = font(SERIF_B, 27)
    f_sbody = font(SANS, 16)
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

    lead = LEADS[version]
    # ---- lead kicker
    y = 182
    d.text((W / 2 - d.textlength(lead["kicker"], font=f_kick) / 2, y),
           lead["kicker"], font=f_kick, fill=red)
    y += 30
    # ---- lead headline, BIG, at the top
    lines = wrap(d, lead["headline"], f_head, W - 2 * M - 10)
    y = centered(d, W / 2, y, lines, f_head, INK, leading=58)
    y += 10
    # ---- lead picture
    scene_h = 135
    draw_scene(d, (M, y, W - M, y + scene_h), lead["scene"], deep, pale)
    y += scene_h + 12
    # ---- lead standfirst
    slines = wrap(d, lead["standfirst"], f_stand, W - 2 * M - 60)
    y = centered(d, W / 2, y, slines, f_stand, INK, leading=28)
    y += 10
    d.line([(M, y), (W - M, y)], fill=RULE, width=2)
    grid_top = y + 16

    # ---- footer (fixed at the bottom so it is never cut off)
    foot_rule_y = 950
    # ---- supporting stories: two columns, two rows, filling to the footer
    col_w = (W - 2 * M - 24) // 2
    row_h = max(150, (foot_rule_y - grid_top) // 2)
    for i, st in enumerate(SUPPORT[version]):
        cx0 = M + (i % 2) * (col_w + 24)
        cy0 = grid_top + (i // 2) * row_h
        d.line([(cx0, cy0), (cx0 + col_w, cy0)], fill=deep, width=4)
        d.text((cx0, cy0 + 10), st["kicker"], font=f_skick, fill=red)
        draw_icon(d, cx0 + col_w - 18, cy0 + 26, st["icon"], deep)
        hlines = wrap(d, st["head"], f_shead, col_w - 52)
        yy = left(d, cx0, cy0 + 32, hlines, f_shead, INK, leading=31)
        blines = wrap(d, st["body"], f_sbody, col_w)
        left(d, cx0, yy + 4, blines, f_sbody, MUTED, leading=20)

    y = foot_rule_y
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
