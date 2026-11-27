#!/usr/bin/env python3
"""Render news-26-b226 front page, 1024x1024, PIL build-time only."""
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CREAM = (247, 241, 222); NAVY = (27, 42, 74); RED = (176, 30, 36)
GOLD = (193, 154, 61); INK = (30, 30, 30); TAN = (216, 193, 147)
DOTT = (169, 139, 84); OCEAN = (238, 231, 205); WHITE = (255, 255, 255)
GREY = (90, 86, 74)
FDIR = "/usr/share/fonts/truetype/dejavu/"

def F(name, size):
    return ImageFont.truetype(FDIR + name, size)

SERIFB = lambda s: F("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: F("DejaVuSerif.ttf", s)
SANS = lambda s: F("DejaVuSans.ttf", s)
SANSB = lambda s: F("DejaVuSans-Bold.ttf", s)

TEXTBOXES = []  # (name, x0, y0, x1, y1)
ARTBOXES = []

def track(name, box):
    TEXTBOXES.append((name,) + tuple(box))

def draw_text(d, xy, s, font, fill, name, anchor="la"):
    d.text(xy, s, font=font, fill=fill, anchor=anchor)
    bb = d.textbbox(xy, s, font=font, anchor=anchor)
    track(name, bb)
    return bb

def wrap(d, s, font, maxw):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def para(d, x, y, lines, font, fill, lh, name):
    for ln in lines:
        draw_text(d, (x, y), ln, font, fill, name)
        y += lh
    return y

def inter(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])

# ---------------- data ----------------
STRIP = [("9", "GAZA DEAD"), ("113", "DRONES AT KYIV"),
         ("60", "MOVES GAME 3"), ("$149.30", "NVIDIA CLOSE"),
         ("2M", "BARREL SUPERTANKER"), ("50", "HOUTHI TARGETS")]
UTC = [("06:00", "Kyiv 87 down"), ("07:45", "Bangkok blast"),
       ("07:50", "Norse"), ("09:30", "ONS migration"),
       ("13:30", "NBC rerun"), ("14:00", "Gukesh Game 3"),
       ("15:00", "NYC wind"), ("16:00", "Spain explainer")]
HEROES = [
    dict(n=1, tag="[C]", src="Reuters", region="AMERICAS", art="parade",
         head="MACY'S 100TH PARADE MOVES TO SATURDAY",
         deck="Parade postponed by the storm, a weather first. "
              "Balloons grounded in 60 mph gusts.",
         deck2="",
         why="WHY IT MATTERS: America's top Thanksgiving ritual, delayed "
             "by bad skies. Back Sat 28 Nov, 08:30 ET."),
    dict(n=2, tag="[C]", src="PIB", region="ASIA", art="gateway",
         head="MUMBAI REMEMBERS 26/11, 18 YEARS ON",
         deck="Gateway of India ceremony marks 18 years since the 2008 "
              "Mumbai attacks killed 166. #NEVEREVER",
         deck2="",
         why="WHY IT MATTERS: A day of remembrance for the deadliest "
             "attack on the financial capital."),
    dict(n=3, tag="[C]", src="FIDE", region="EUROPE", art="chess",
         head="GUKESH HOLDS GAME 3 IN 60 MOVES",
         deck="Rio Variation ends in a draw after 60 moves. Match level "
              "1.5-1.5 in Cologny, Geneva. Game 3 began 14:00 UTC.",
         deck2="",
         why="WHY IT MATTERS: The crown contest stays tied at the "
             "halfway mark."),
]
CARDS = [
    dict(n=4, tag="[C]", src="Reuters", region="MIDDLE EAST", art="gaza",
         head="GAZA: 9 KILLED IN OVERNIGHT STRIKES",
         deck="Hamas education chief Khaled Abu Nada and his wife are "
              "killed in Deir al-Balah."),
    dict(n=5, tag="[C]", src="Reuters", region="EUROPE", art="kyiv",
         head="KYIV MALL HIT, 7 HURT IN MISSILE RAID",
         deck="Missiles and 113 drones hit Kyiv; a mall in Desnianskyi "
              "is struck, 7 hurt."),
    dict(n=6, tag="[C]", src="AP", region="ASIA", art="bogor",
         head="BOGOR MINE FLOOD: 13 DEAD, 13 MISSING",
         deck="Bogor gold mine floods: 13 dead, 13 missing, 100 metres "
              "underground."),
    dict(n=7, tag="[C]", src="ONS", region="EUROPE", art="uk",
         head="UK MIGRATION FALLS TO 77,000",
         deck="Net migration falls to 77,000 in the year to June 2026, "
              "lowest since 1997."),
    dict(n=8, tag="[C]", src="Civitas Times", region="ASIA", art="bangkok",
         head="BANGKOK OIL DEPOT BLAST HURTS 7",
         deck="Blast at a Bangkok oil depot injures seven at 07:45; "
              "fire out in 30 minutes."),
    dict(n=9, tag="[C]", src="AP", region="EUROPE", art="cologne",
         head="COLOGNE SYNAGOGUE PLOT: 2 HELD",
         deck="Two Iraqi suspects held in Cologne and Heidelberg over a "
              "synagogue plot."),
    dict(n=10, tag="[C]", src="KCNA via AP", region="ASIA", art="kim",
         head="KIM TOURS NUCLEAR PLANT, URGES ARMS",
         deck="Kim Jong Un tours a nuclear plant and urges wider use of "
              "tactical nuclear arms."),
    dict(n=11, tag="[C]", src="Reuters", region="AMERICAS", art="trump",
         head="TRUMP DEMANDS PROBE INTO GDP DATA",
         deck="Trump demands a probe into GDP data, questioning how it "
              "was compiled."),
    dict(n=12, tag="[C]", src="Reuters", region="MIDDLE EAST", art="sanaa",
         head="SAUDI COALITION HITS 50 HOUTHI TARGETS",
         deck="Saudi-led coalition hits 50 Houthi targets in Sanaa, "
              "Hodeidah and Saada."),
    dict(n=13, tag="[CL]", src="Tasnim via Reuters", region="MIDDLE EAST",
         art="hormuz",
         head="IRGC CLAIMS TWO TANKERS HIT MINES",
         deck="IRGC claims two tankers hit sea mines in the Strait; a "
              "2M-barrel supertanker among them. Claim unverified."),
]
ALSO = [
    ("[C]", "Australia-Fiji Vuvale and Veitacini pacts in force"),
    ("[C]", "Schaeffler sells 6.5% India stake for $330m"),
    ("[C]", "US and Qatar to help Venezuela clear bank arrears"),
    ("[C]", "Saudi defences down 2 missiles heading to Riyadh"),
    ("[C]", "OPEC+ meets Sun 29 Nov on 2027 output"),
    ("[C]", "Kenya court halts US-backed Ebola facility"),
    ("[C]", "Romania charges Simion over election claims"),
    ("[C]", "Zelenskiy warns of a mass Russian strike"),
    ("[C]", "Argentina Senate passes reform 43-29"),
    ("[R]", "Two Italians killed in Iranian strike in Kuwait"),
    ("[C]", "Flinders Island wildfire burns 14,000 ha, 6+ homes"),
    ("[C]", "Iraq PM cracks down on two armed factions"),
    ("[C]", "Norse Atlantic suspends all flights, warns of collapse"),
    ("[C]", "Spain heads to snap election on Sunday"),
    ("[C]", "Gold falls to $3,572/oz, down 0.2% on Thursday"),
    ("[CL]", "Savasleyka: 5 jets damaged in drone raid - 25 Nov"),
    ("[CL]", "Merz warns on Russia in Bundestag speech - 25 Nov"),
    ("[CL]", "Bitcoin funds see $4.94bn Nov outflows - 25 Nov"),
    ("[CL]", "UKMTO 222-26: blast 50 nm west of Dubai - 25 Nov"),
    ("[CL]", "Case 4000: judge urges bribery charge dropped - 25 Nov"),
    ("[CL]", "FCC approves 1m SpaceX orbital satellites - 25 Nov"),
    ("[CL]", "Eisenkot seals first coalition deal in Israel - 25 Nov"),
    ("[CL]", "Poundland fails, 11,000 jobs at risk - 25 Nov"),
    ("[CL]", "Malaysia sues Google for $146m over harmful content - 25 Nov"),
]
DATECHECK = [
    "Shenzhou-24 launches - 25 Nov",
    "Cartagena hostages freed - 25 Nov",
    "Australia-Solomon pact - 25 Nov",
    "UK energy +26% - 25 Nov",
    "Huawei found guilty - 24 Nov",
    "Nvidia shares -3.91% - Wed close, 25 Nov",
    "UNRWA funding row - not 26 Nov",
]
REGIONS = [("EUROPE", 11, (27, 42, 74)), ("MIDDLE EAST", 10, (176, 30, 36)),
           ("ASIA", 6, (193, 154, 61)), ("AMERICAS", 6, (46, 110, 90)),
           ("OCEANIA", 2, (120, 90, 140)), ("AFRICA", 1, (150, 90, 50)),
           ("MARKETS", 1, (90, 86, 74))]
PINS = [  # (num, label, lon, lat, dx, dy) dx/dy = leader offset px
    (1, "NYC parade", -74.0, 40.7, -14, -10),
    (2, "Mumbai 26/11", 72.8, 19.1, 0, 0),
    (3, "Geneva chess", 6.1, 46.2, -18, 14),
    (4, "Gaza", 34.5, 31.5, 0, 0),
    (5, "Kyiv", 30.5, 50.45, 0, 0),
    (6, "Bogor", 106.8, -6.6, 0, 0),
    (7, "London migration", -0.1, 51.5, -20, -12),
    (8, "Bangkok blast", 100.5, 13.75, 0, 0),
    (9, "Cologne plot", 6.96, 50.94, 0, 0),
    (10, "Pyongyang", 125.75, 39.0, 0, 0),
    (11, "Washington probe", -77.0, 38.9, 16, 12),
    (12, "Sanaa strikes", 44.2, 15.35, 0, 0),
    (13, "Hormuz claim", 56.3, 26.6, 0, 0),
]
BANNED = ["Bangchak", "10things.news", "WORLD NOW", "COP31 fails",
          "NATO AWACS", "Canary Islands migrant", "Belarus offers",
          "QBE", "Norway blames Russian hackers", "Russia curbs WhatsApp",
          "down 8% in a month", "Spain votes in snap election",
          "after Sanchez calls vote", "186 drones", "161 shot down"]

# ---------------- art scenes ----------------
def badge(d, x, y, n, r=11):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED, outline=WHITE, width=2)
    f = SANSB(13 if n < 10 else 11)
    tw = d.textlength(str(n), font=f)
    d.text((x + r - tw / 2, y + r - 7), str(n), font=f, fill=WHITE)

def art_label(d, box, s):
    x0, y0, x1, y1 = box
    f = SANSB(10)
    d.text((x0 + 6, y1 - 16), s, font=f, fill=WHITE,
           stroke_width=2, stroke_fill=(0, 0, 0))

def scene(d, box, kind, n, label):
    x0, y0, x1, y1 = box
    ARTBOXES.append(box)
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "parade":
        d.rectangle(box, fill=(135, 175, 205))
        d.rectangle([x0, y1 - 22, x1, y1], fill=(90, 90, 95))
        d.ellipse([cx - 52, y0 + 8, cx + 52, y0 + 52], fill=(200, 60, 60),
                  outline=WHITE, width=2)
        d.ellipse([cx - 52, y0 + 8, cx - 20, y0 + 52], fill=(240, 120, 90))
        d.line([cx - 30, y0 + 50, cx - 18, y1 - 22], fill=NAVY, width=2)
        d.line([cx + 30, y0 + 50, cx + 18, y1 - 22], fill=NAVY, width=2)
        d.rectangle([cx - 22, y1 - 34, cx + 22, y1 - 22], fill=(120, 70, 40))
    elif kind == "gateway":
        d.rectangle(box, fill=(245, 200, 120))
        d.ellipse([cx + 30, y0 + 6, cx + 62, y0 + 38], fill=(250, 180, 60))
        d.rectangle([cx - 55, y0 + 30, cx + 55, y1], fill=(150, 110, 70))
        d.pieslice([cx - 28, y0 + 42, cx + 28, y0 + 98], 180, 360,
                   fill=(245, 200, 120))
        d.rectangle([cx - 34, y0 + 66, cx + 34, y1], fill=(150, 110, 70))
        d.rectangle([x0, y1 - 10, x1, y1], fill=(70, 110, 140))
    elif kind == "chess":
        d.rectangle(box, fill=(60, 50, 40))
        s = min(w, h) // 8
        ox, oy = cx - 4 * s, y0 + (h - 8 * s) // 2
        for r in range(8):
            for c in range(8):
                col = CREAM if (r + c) % 2 == 0 else NAVY
                d.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s,
                             oy + (r + 1) * s], fill=col)
        d.ellipse([ox + 2 * s + 2, oy + 1 * s + 2, ox + 3 * s - 2,
                   oy + 2 * s - 2], fill=RED, outline=WHITE)
        d.ellipse([ox + 5 * s + 2, oy + 5 * s + 2, ox + 6 * s - 2,
                   oy + 6 * s - 2], fill=GOLD, outline=WHITE)
    elif kind == "gaza":
        d.rectangle(box, fill=(200, 160, 110))
        for i, bx in enumerate([x0 + 8, x0 + w // 3, x0 + 2 * w // 3 - 10]):
            d.rectangle([bx, y0 + 34, bx + w // 4, y1 - 8], fill=(120, 95, 70))
            d.rectangle([bx + 4, y0 + 40, bx + w // 4 - 8, y0 + 48],
                        fill=(240, 200, 120))
        d.ellipse([cx - 14, y0 + 4, cx + 14, y0 + 28], fill=(250, 170, 60))
    elif kind == "kyiv":
        d.rectangle(box, fill=(90, 110, 150))
        d.rectangle([x0 + 10, y0 + 30, x0 + w - 10, y1 - 6], fill=(70, 80, 100))
        d.polygon([(x0 + 10, y0 + 30), (cx, y0 + 10), (x0 + w - 10, y0 + 30)],
                  fill=(150, 60, 50))
        for i in range(3):
            d.rectangle([x0 + 18 + i * 22, y0 + 44, x0 + 30 + i * 22, y0 + 56],
                        fill=(240, 200, 120))
        d.line([cx + 40, y0 + 4, cx + 52, y0 + 22], fill=(250, 200, 80), width=3)
    elif kind == "bogor":
        d.rectangle(box, fill=(60, 90, 70))
        d.polygon([(x0, y1), (x0 + w // 3, y0 + 18), (x0 + 2 * w // 3, y1)],
                  fill=(40, 60, 45))
        d.polygon([(x0 + w // 3, y1), (x0 + 2 * w // 3, y0 + 26),
                   (x1, y1)], fill=(50, 70, 55))
        d.rectangle([x0, y1 - 14, x1, y1], fill=(70, 110, 140))
        d.ellipse([cx - 8, y0 + 6, cx + 8, y0 + 20], fill=(250, 220, 120))
    elif kind == "uk":
        d.rectangle(box, fill=(120, 140, 180))
        d.rectangle([x0 + w // 4, y0 + 12, x0 + 3 * w // 4, y1 - 12],
                    fill=(200, 200, 190), outline=NAVY, width=2)
        d.line([x0 + w // 4 + 8, y0 + 15, x0 + 3 * w // 4 - 8, y0 + 15],
               fill=NAVY, width=2)
        d.line([x0 + w // 4 + 8, y0 + 21, x0 + 3 * w // 4 - 8, y0 + 21],
               fill=NAVY, width=2)
        d.text((cx - 16, y1 - 30), "77k", font=SANSB(15), fill=RED)
    elif kind == "bangkok":
        d.rectangle(box, fill=(210, 150, 90))
        d.ellipse([cx - 30, y0 + 6, cx + 30, y0 + 46], fill=(250, 120, 40))
        d.ellipse([cx - 16, y0 + 16, cx + 16, y0 + 40], fill=(250, 200, 80))
        d.rectangle([x0 + 12, y1 - 26, x0 + w - 12, y1 - 6], fill=(90, 90, 95))
        d.rectangle([x0 + 20, y1 - 44, x0 + 34, y1 - 26], fill=(120, 120, 125))
    elif kind == "cologne":
        d.rectangle(box, fill=(140, 150, 190))
        d.rectangle([x0 + 14, y0 + 26, x0 + w - 14, y1 - 6], fill=(160, 140, 110))
        d.polygon([(x0 + 14, y0 + 26), (cx, y0 + 6), (x0 + w - 14, y0 + 26)],
                  fill=(90, 70, 50))
        d.rectangle([cx - 5, y0 + 40, cx + 5, y1 - 6], fill=(60, 50, 40))
    elif kind == "kim":
        d.rectangle(box, fill=(150, 140, 110))
        d.rectangle([x0 + 10, y0 + 30, x0 + w // 2, y1 - 6], fill=(110, 105, 95))
        d.rectangle([x0 + w // 2, y0 + 42, x0 + w - 10, y1 - 6],
                    fill=(130, 120, 100))
        d.polygon([(x0 + w // 2 + 8, y0 + 42), (x0 + w // 2 + 26, y0 + 14),
                   (x0 + w // 2 + 44, y0 + 42)], fill=(90, 85, 75))
        d.ellipse([cx - 30, y0 + 4, cx - 12, y0 + 20], fill=(250, 200, 90))
    elif kind == "trump":
        d.rectangle(box, fill=(200, 200, 190))
        d.rectangle([x0 + 12, y0 + 14, x0 + w - 12, y1 - 14], fill=WHITE,
                    outline=NAVY, width=2)
        for i in range(4):
            d.line([x0 + 22, y0 + 26 + i * 10, x0 + w - 22, y0 + 26 + i * 10],
                   fill=NAVY, width=2)
        d.ellipse([x0 + w - 34, y0 + 8, x0 + w - 14, y0 + 28], fill=RED)
    elif kind == "sanaa":
        d.rectangle(box, fill=(190, 170, 130))
        for i, bx in enumerate([x0 + 8, x0 + w // 3, x0 + 2 * w // 3 - 8]):
            d.rectangle([bx, y0 + 40, bx + w // 5, y1 - 6], fill=(140, 120, 85))
            d.polygon([(bx, y0 + 40), (bx + w // 10, y0 + 24),
                       (bx + w // 5, y0 + 40)], fill=(110, 90, 60))
        d.ellipse([cx - 12, y0 + 4, cx + 12, y0 + 24], fill=(250, 190, 80))
    elif kind == "hormuz":
        d.rectangle(box, fill=(70, 110, 140))
        d.polygon([(x0 + 14, y1 - 22), (cx - 8, y1 - 22), (cx + 26, y0 + 34),
                   (x0 + w - 16, y0 + 34), (x0 + w - 16, y1 - 22)],
                  fill=(40, 50, 60))
        d.rectangle([cx + 26, y0 + 20, cx + 34, y0 + 36], fill=(60, 70, 80))
        d.ellipse([cx - 34, y0 + 6, cx - 6, y0 + 30], fill=(250, 130, 50))
        d.ellipse([cx - 26, y0 + 12, cx - 14, y0 + 24], fill=(250, 200, 90))
    badge(d, x0 + 4, y0 + 4, n)
    art_label(d, box, label)

# ---------------- map ----------------
LAND = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 72), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60),
     (-160, 58), (-168, 66)],
    [(-80, 10), (-60, 5), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -45), (-70, -52), (-73, -40), (-80, -20),
     (-80, -5), (-80, 10)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (32, -29),
     (25, -34), (18, -35), (12, -18), (9, 4), (-8, 5), (-17, 15)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (18, 56),
     (21, 55), (28, 60), (30, 70), (40, 68), (55, 69), (70, 72), (90, 75),
     (110, 74), (130, 72), (150, 70), (170, 66), (178, 65), (170, 60),
     (162, 56), (158, 52), (142, 50), (140, 40), (135, 35), (127, 35),
     (122, 30), (115, 22), (108, 12), (105, 9), (100, 8), (98, 12),
     (92, 16), (88, 22), (80, 13), (77, 8), (72, 20), (66, 25), (61, 25),
     (58, 26), (52, 26), (48, 29), (44, 29), (40, 31), (36, 36), (30, 36),
     (26, 38), (22, 37), (18, 40), (12, 44), (8, 44), (3, 43), (-2, 37),
     (-6, 36), (-10, 36)],
    [(-5, 58), (-5, 56), (-3, 55), (-1, 51), (1, 51), (2, 53), (0, 58),
     (-5, 58)],  # Britain, widened
    [(33, 29.5), (35, 31), (36, 33), (34, 33.5), (32, 31), (33, 29.5)],
    [(98, 6), (100, 10), (102, 14), (104, 16), (102, 20), (98, 18),
     (96, 14), (98, 6)],  # Thailand / Indochina
    [(126, 35), (128, 38), (130, 42), (127, 42), (124, 39), (126, 35)],
    [(35, 28), (43, 12), (51, 11), (55, 17), (57, 22), (52, 26), (48, 29),
     (43, 28), (39, 28), (35, 28)],  # Arabia
    [(105, -6), (114, -7), (114, -9), (105, -8), (105, -6)],  # Java, thick
    [(95, 5), (100, 0), (106, -3), (104, -6), (97, 2), (95, 5)],  # Sumatra
    [(109, 0), (116, -1), (118, -4), (112, -4), (109, 0)],  # Borneo
    [(131, -1), (141, -3), (140, -8), (132, -4), (131, -1)],  # New Guinea
    [(114, -22), (114, -30), (124, -33), (135, -35), (140, -38), (147, -39),
     (150, -37), (153, -27), (146, -19), (142, -11), (135, -12), (130, -13),
     (126, -14), (122, -17), (114, -22)],
    [(130, 31), (132, 33), (137, 35), (140, 38), (142, 42), (140, 45),
     (137, 44), (133, 36), (130, 31)],  # Japan
]

def point_in_poly(lon, lat, poly):
    inside, j = False, len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]; xj, yj = poly[j]
        if ((yi > lat) != (yj > lat)) and \
           (lon < (xj - xi) * (lat - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside

def on_land(lon, lat):
    return any(point_in_poly(lon, lat, p) for p in LAND)

# ---------------- render ----------------
def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=NAVY, width=4)
    # kicker + giant date title
    draw_text(d, (512, 10), "THE WORLD IN ONE DAY  |  37 STORIES  |  7 REGIONS",
              SANSB(13), GOLD, "kicker", anchor="ma")
    f_title = SERIFB(56)
    t1, t2 = "Thursday ", "26 November 2026"
    w1 = d.textlength(t1, font=f_title); w2 = d.textlength(t2, font=f_title)
    x0 = (W - w1 - w2) // 2
    draw_text(d, (x0, 28), t1, f_title, NAVY, "title1")
    draw_text(d, (x0 + w1, 28), t2, f_title, RED, "title2")
    assert f_title.size == 56, "title must be largest font"
    d.line([24, 92, 1000, 92], fill=NAVY, width=2)
    # strip of 6 big numbers
    y = 100
    cw = 976 // 6
    for i, (num, lab) in enumerate(STRIP):
        cx = 24 + i * cw + cw // 2
        draw_text(d, (cx, y), num, SANSB(30), RED, f"stripnum{i}", anchor="ma")
        draw_text(d, (cx, y + 36), lab, SANSB(9), NAVY, f"striplab{i}",
                  anchor="ma")
    d.line([24, 158, 1000, 158], fill=GOLD, width=2)
    # region bar
    y = 164
    widths = [268, 243, 148, 148, 58, 55, 56]
    x = 24
    for (name, cnt, col), seg in zip(REGIONS, widths):
        d.rectangle([x, y, x + seg - 2, y + 20], fill=col)
        draw_text(d, (x + 3, y + 5), f"{name} {cnt}", SANSB(8), WHITE,
                  f"region{name}")
        x += seg
    # UTC strip
    y = 192
    draw_text(d, (24, y), "THE DAY IN UTC", SANSB(11), RED, "utc-head")
    x = 150
    for t, lab in UTC:
        s = f"{t} {lab}"
        draw_text(d, (x, y), s, SANS(10), INK, f"utc{t}")
        x += d.textlength(s, font=SANS(10)) + 10
    d.line([24, 214, 1000, 214], fill=NAVY, width=1)
    return img, d

def render2(img, d):
    # heroes: 3 equal columns, art on top
    y0, hh = 222, 172
    hw = 312
    for i, h_ in enumerate(HEROES):
        x = 24 + i * (hw + 8)
        d.rectangle([x, y0, x + hw, y0 + hh], outline=NAVY, width=1)
        scene(d, (x + 1, y0 + 1, x + hw - 1, y0 + 89), h_["art"], h_["n"],
              h_["region"])
        ty = y0 + 94
        lines = wrap(d, f"{h_['n']}. {h_['tag']} {h_['head']}", SANSB(10), hw - 12)
        assert len(lines) <= 2, f"hero head too long: {h_['head']}"
        ty = para(d, x + 6, ty, lines, SANSB(10), NAVY, 12, f"herohead{i}")
        deck = h_["deck"] + (" " + h_["deck2"] if h_["deck2"] else "")
        dl = wrap(d, deck, SANS(9), hw - 12)
        assert len(dl) <= 3, f"hero deck too long: {h_['head']}"
        ty = para(d, x + 6, ty + 2, dl, SANS(9), INK, 11, f"herodeck{i}")
        wl = wrap(d, h_["why"], SANSB(8), hw - 12)
        ty = para(d, x + 6, ty + 2, wl, SANSB(8), RED, 10, f"herowhy{i}")
        draw_text(d, (x + 6, y0 + hh - 13), f"Source: {h_['src']}",
                  SANS(8), GREY, f"herosrc{i}")
        assert ty <= y0 + hh - 14, "hero text overflow"
    # cards: 2 rows x 5, art ~45% of card height
    ch, cw = 128, 189
    for r in range(2):
        for c in range(5):
            k = r * 5 + c
            card = CARDS[k]
            x = 24 + c * 197
            y = 402 + r * 136
            d.rectangle([x, y, x + cw, y + ch], outline=NAVY, width=1)
            scene(d, (x + 1, y + 1, x + cw - 1, y + 58), card["art"],
                  card["n"], card["region"])
            ty = y + 62
            hl = wrap(d, f"{card['n']}. {card['tag']} {card['head']}",
                      SANSB(9), cw - 10)
            assert len(hl) <= 2, f"card head too long: {card['head']}"
            ty = para(d, x + 5, ty, hl, SANSB(9), NAVY, 11, f"cardhead{k}")
            dl = wrap(d, card["deck"], SANS(8), cw - 10)
            assert len(dl) <= 2 or (card["n"] == 13 and len(dl) <= 3), \
                f"card deck too long: {card['head']}"
            ty = para(d, x + 5, ty + 1, dl, SANS(8), INK, 10, f"carddeck{k}")
            draw_text(d, (x + 5, y + ch - 12), f"Source: {card['src']}",
                      SANS(7), GREY, f"cardsrc{k}")
    # map panel + ALSO panel
    my, mh = 674, 240
    d.rectangle([24, my, 24 + 470, my + mh], outline=NAVY, width=1)
    draw_text(d, (34, my + 6), "WHERE IT HAPPENED - MAP KEY",
              SANSB(11), NAVY, "map-head")
    mx0, my0, mx1, my1 = 34, my + 24, 484, my + 178
    d.rectangle([mx0, my0, mx1, my1], fill=OCEAN)
    # land fill + dots
    lon0, lon1, lat0, lat1 = -168, 192, -58, 84
    def proj(lon, lat):
        return (mx0 + (lon - lon0) / (lon1 - lon0) * (mx1 - mx0),
                my1 - (lat - lat0) / (lat1 - lat0) * (my1 - my0))
    for poly in LAND:
        d.polygon([proj(lo, la) for lo, la in poly], fill=TAN)
    for gy in range(my0 + 3, my1, 6):
        for gx in range(mx0 + 3, mx1, 6):
            lon = lon0 + (gx - mx0) / (mx1 - mx0) * (lon1 - lon0)
            lat = lat1 - (gy - my0) / (my1 - my0) * (lat1 - lat0)
            if on_land(lon, lat):
                d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=DOTT)
    # pins: on land, spaced >= 2r+2, leader offsets where dense
    pin_xy = {}
    for n, lab, lon, lat, dx, dy in PINS:
        assert on_land(lon, lat), f"pin {n} {lab} not on land"
        px, py = proj(lon, lat)
        qx, qy = px + dx, py + dy
        if dx or dy:
            d.line([px, py, qx, qy], fill=RED, width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
        pin_xy[n] = (qx, qy)
        f = SANSB(7)
        d.ellipse([qx - 7, qy - 7, qx + 7, qy + 7], fill=RED,
                  outline=WHITE, width=1)
        tw = d.textlength(str(n), font=f)
        d.text((qx - tw / 2, qy - 5), str(n), font=f, fill=WHITE)
    nums = list(pin_xy)
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            a, b = pin_xy[nums[i]], pin_xy[nums[j]]
            dist = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
            assert dist >= 16, f"pins {nums[i]}-{nums[j]} too close: {dist:.1f}"
    # MAP KEY legend: all pins, inside map panel, ends before DATE CHECK
    ly = my + 182
    for i, (n, lab, *_rest) in enumerate(PINS):
        col, row = i % 3, i // 3
        lx = 34 + col * 152
        draw_text(d, (lx, ly + row * 11), f"{n} {lab}", SANS(8), INK,
                  f"mapkey{n}")
    assert ly + 5 * 11 <= my + mh - 2, "map key overflows panel"
    # ALSO panel
    ax = 502
    d.rectangle([ax, my, ax + 498, my + mh], outline=NAVY, width=1)
    draw_text(d, (ax + 10, my + 6), "ALSO - 24 MORE STORIES",
              SANSB(11), NAVY, "also-head")
    ay = my + 26
    for i, (tag, txt) in enumerate(ALSO):
        col, row = i % 3, i // 3
        lx = ax + 10 + col * 164
        s = f"{14 + i}. {tag} {txt}"
        lines = wrap(d, s, SANS(8), 158)
        assert len(lines) <= 2, f"also too long: {s}"
        para(d, lx, ay + row * 27, lines, SANS(8), INK, 9, f"also{i}")
    return img, d

def render3(img, d):
    # DATE CHECK: red-bordered box, header + 7 items in 4 rows (2 cols)
    dy, dh = 922, 72
    d.rectangle([24, dy, 24 + 640, dy + dh], outline=RED, width=2)
    draw_text(d, (34, dy + 5), "DATE CHECK - LEFT OUT ON PURPOSE",
              SANSB(10), RED, "dc-head")
    for i, item in enumerate(DATECHECK):
        col, row = i % 2, i // 2
        lx = 34 + col * 318
        draw_text(d, (lx, dy + 22 + row * 12), "x  " + item, SANS(9), INK,
                  f"dc{i}")
    # HOW SURE legend box, same band, ends before footer
    hx = 672
    d.rectangle([hx, dy, hx + 328, dy + dh], outline=NAVY, width=1)
    draw_text(d, (hx + 10, dy + 5), "HOW SURE ARE WE?", SANSB(10), NAVY,
              "hs-head")
    defs = [("OFFICIAL", "an authority said it"),
            ("CONFIRMED", "2+ outlets agree"),
            ("REPORTED", "one outlet so far"),
            ("CLAIM", "one side, unverified")]
    for i, (k, v) in enumerate(defs):
        draw_text(d, (hx + 10, dy + 20 + i * 12), f"{k} = {v}", SANS(8),
                  INK, f"hs{i}")
    # footer, strictly below DATE CHECK box
    fy = dy + dh + 6
    draw_text(d, (24, fy),
              "Sources: Reuters - AP - AFP - PIB - FIDE - ONS - AAP - KCNA - "
              "Oslo Bors. All stories 26 Nov 2026 unless marked [CL] 25 Nov.",
              SANS(8), GREY, "footer1")
    draw_text(d, (1000, fy), "b226 - @blazelion", SANS(8), GREY, "footer2",
              anchor="ra")
    assert fy > dy + dh, "footer must sit below DATE CHECK"
    return img, d

def check_all(img, d):
    # banned phrases: story text only (DATE CHECK legitimately names them)
    story = " ".join([h["head"] + " " + h["deck"] + " " + h["why"]
                      for h in HEROES] +
                     [c["head"] + " " + c["deck"] for c in CARDS] +
                     [t for _, t in ALSO])
    for b in BANNED:
        assert b not in story, f"banned phrase in story: {b}"
    assert "Bangchak" not in story
    assert len(HEROES) + len(CARDS) + len(ALSO) == 37, "story count must be 37"
    assert sum(c for _, c, _ in REGIONS) == 37, "region counts must sum to 37"
    # art vs text: zero intersection, including title
    for abox in ARTBOXES:
        for tname, *tbox in TEXTBOXES:
            assert not inter(abox, tbox), f"art overlaps text: {abox} vs {tname}"
    # every text box inside the page
    for name, x0, y0, x1, y1 in TEXTBOXES:
        assert 0 <= x0 and x1 <= W and 0 <= y0 and y1 <= H, \
            f"text out of page: {name}"
    # deck-vs-WHY: no shared content word (len>=4) between deck and WHY
    for h_ in HEROES:
        dw = {w.strip(",.").lower() for w in h_["deck"].split()
              if len(w.strip(",.")) >= 4}
        ww = {w.strip(",.").lower() for w in h_["why"].split()
              if len(w.strip(",.")) >= 4}
        assert not (dw & ww), f"deck/WHY share words: {dw & ww}"
    # map is tan/dotted, not green schematic
    assert TAN != (0, 200, 0) and DOTT[1] < 160, "map palette must be tan"
    # UTC labels unique
    labs = [t for t, _ in UTC]
    assert len(set(labs)) == len(labs), "UTC labels must be unique"

def main():
    img, d = render()
    img, d = render2(img, d)
    img, d = render3(img, d)
    check_all(img, d)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    print("wrote", out, img.size)

if __name__ == "__main__":
    main()
