# THE WORLD - Saturday 5 December 2026, in one image.
# A newspaper front page drawn procedurally with the Python standard
# library only: masthead with the date, four lead stories with drawn
# scenes, a world-map strip marking ten fronts, a dense grid of forty
# more stories across regions and fields, and a bottom ticker with a
# date check and sources. Fully deterministic: no randomness, no
# network, no clock, so two runs write byte-identical PNGs.
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, each row a 5-char string ('#' = ink). Uppercase,
# digits and punctuation only; all copy is uppercased before drawing.
FONT = {
    'A': ("..#..", ".#.#.", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '(': ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ')': ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.###", "#..##"),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '&': (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '*': (".....", ".#.#.", ".###.", "#####", ".###.", ".#.#.", "....."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.#..", "#....", ".###."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap(text, max_chars):
    """Greedy word wrap; overlong words are hard-split."""
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for w in words:
            while len(w) > max_chars:
                if cur:
                    lines.append(cur)
                    cur = ""
                lines.append(w[:max_chars])
                w = w[max_chars:]
            if not cur:
                cur = w
            elif len(cur) + 1 + len(w) <= max_chars:
                cur = cur + " " + w
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def _set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = color

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            row = color * (x1 - x0)
            self.px[base:base + (x1 - x0) * 3] = row

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, dx * 2 + 1, 1, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[' '])
            for gy in range(7):
                row = glyph[gy]
                for gx in range(5):
                    if row[gx] == '#':
                        self.rect(cx + gx * scale, y + gy * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, y, s, scale, color):
        x = (self.w - text_width(s, scale)) // 2
        self.text(x, y, s, scale, color)
        return x


# ---------------------------------------------------------------- PNG
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)


# ---------------------------------------------------------------- palette
PAPER = bytes((246, 241, 227))
NAVY = bytes((20, 33, 61))
GOLD = bytes((244, 197, 66))
INK = bytes((26, 26, 26))
RED = bytes((176, 58, 46))
WHITE = bytes((255, 255, 255))
OCEAN = bytes((207, 227, 238))
LAND = bytes((138, 168, 124))
DOT = bytes((192, 57, 43))

REGION_COLORS = {
    "USA": (176, 58, 46), "RUSSIA": (125, 60, 152),
    "INDONESIA": (30, 132, 73), "HORMUZ": (183, 149, 11),
    "EUROPE": (46, 134, 193), "CLIMATE": (20, 143, 119),
    "TECH": (108, 52, 131), "MARKETS": (147, 81, 22),
    "UK": (26, 82, 118), "ASIA": (17, 122, 101),
    "MIDDLE EAST": (146, 43, 33), "AMERICAS": (126, 81, 9),
    "SPORT": (31, 97, 141), "SPACE": (74, 35, 90),
    "ECONOMY": (125, 102, 8), "UKRAINE": (44, 62, 80),
    "CULTURE": (160, 64, 0), "ENERGY": (14, 98, 81),
}

# ---------------------------------------------------------------- stories
# Four leads: (kicker, headline, body, scene)
LEADS = [
    ("USA - JUSTICE",
     "FIRING SQUAD AT FORT HOOD TODAY",
     "Supreme Court clears the way. Nidal Hasan faces a firing squad "
     "at 1pm CT, the first US military execution since 1961.",
     "court"),
    ("RUSSIA - BLAST",
     "BLAST AT SAROV NUCLEAR CENTRE",
     "Explosion and fire kill 5 at Russia's main nuclear arms "
     "research site. Officials say no radiation leaked.",
     "blast"),
    ("INDONESIA - UNREST",
     "PAPUA: 62 DEAD IN UNREST",
     "Death toll rises after independence-anniversary violence. "
     "69 hurt, 11,000 displaced; worst in Wamena.",
     "papua"),
    ("HORMUZ - STANDOFF",
     "BLOCKADE STANDOFF AT HORMUZ",
     "Iran asks the UN to end the US naval blockade. CENTCOM says "
     "163 ships turned back; tankers hit mines.",
     "ship"),
]

# Forty more: (region, headline). Each wraps to two lines at scale 2.
GRID = [
    ("EUROPE", "40 NATIONS IN PARIS VOW TOUGHER SHADOW-FLEET ACTION"),
    ("CLIMATE", "STRONGEST EL NINO SINCE 1950, WARNS WMO; PEAK DUE DEC-JAN"),
    ("TECH", "NVIDIA CHIEF HUANG GRILLED IN SENATE OVER AI CHIPS SMUGGLED TO CHINA"),
    ("MARKETS", "BITCOIN HITS TWO-YEAR LOW, BELOW $50,000, ON AI ENCRYPTION FEARS"),
    ("UK", "KING CHARLES HOSTS TECH GIANTS; 10 RULES AGREED FOR AI DEVELOPMENT"),
    ("USA", "EX-TRUMP ADVISER JOHN BOLTON JAILED 6 MONTHS OVER CLASSIFIED INFO"),
    ("USA", "JUDGE LETS KENNEDY CENTER CLOSE FOR TWO YEARS FOR RENOVATION"),
    ("USA", "US JOBS: 6,000 CUT IN NOVEMBER, BUT UNEMPLOYMENT FALLS"),
    ("EUROPE", "WEF OFFERS CHRISTINE LAGARDE ITS TOP JOB AFTER SHE LEAVES ECB"),
    ("USA", "TRUMP HEADS TO ARIZONA TO TOUT TSMC CHIP-FACTORY EXPANSION"),
    ("USA", "4 TEXAS SHERIFF DEPUTIES SHOT AND WOUNDED, SUSPECT DEAD"),
    ("USA", "WARREN BUFFETT BURIED IN SMALL PRIVATE CEREMONY, SON SAYS"),
    ("MARKETS", "AI STOCKS DRAG WALL STREET DOWN AGAIN ON FRIDAY"),
    ("EUROPE", "FRANCE TO BACK TESLA DRIVER-ASSIST AT EU VOTE DEC 15"),
    ("MIDDLE EAST", "ISRAEL STRIKES ARMED SUSPECTS IN SOUTHERN SYRIA"),
    ("ASIA", "KIM JONG UN ENDS FIRST STATE VISIT TO CHINA AFTER 3 DAYS"),
    ("MARKETS", "DOLLAR HITS 21-MONTH HIGH; YEN SLIDES PAST 161"),
    ("ENERGY", "BRENT OIL EASES TO $93 AFTER TOPPING $95"),
    ("SPORT", "F1: ABU DHABI QUALIFYING TODAY; ANTONELLI, 20, ALREADY CHAMPION"),
    ("SPORT", "PREMIER LEAGUE: CHELSEA V LIVERPOOL HEADLINE 7 SATURDAY GAMES"),
    ("AMERICAS", "MAYA ROYAL TOMBS SEALED 1,650 YEARS FOUND IN GUATEMALA"),
    ("AMERICAS", "GONZALEZ RETURNS TO VENEZUELA AFTER 27 MONTHS IN EXILE"),
    ("SPORT", "ITALY WIN FIRST-EVER ODI, BEATING NEPAL BY 7 WICKETS"),
    ("ASIA", "ABBY CHOI EX-HUSBAND CONVICTED OF HER MURDER IN HONG KONG"),
    ("UK", "CYBERATTACK TAKES UK PENSION AND BENEFITS SYSTEMS OFFLINE"),
    ("AMERICAS", "ARGENTINA BID TO BLOCK FALKLANDS OIL DRILLING REJECTED"),
    ("SPACE", "MUSK PLAN FOR A MILLION SPACEX DATA SATELLITES APPROVED"),
    ("TECH", "STARLINK CLEARS SECURITY BAR FOR INDIA LAUNCH"),
    ("USA", "NEW YORK CITY TO BAN FAST E-BIKES AFTER FATAL CRASHES"),
    ("ECONOMY", "NUMBER OF BILLIONAIRES HITS RECORD HIGH"),
    ("UKRAINE", "RUSSIAN DRONE STRIKES KILL AT LEAST 25, INJURE 90+"),
    ("MIDDLE EAST", "HEAVY RAIN FLOODS GAZA TENTS AND HOSPITAL WARDS"),
    ("USA", "TRUMP AND MELANIA LIGHT NATIONAL CHRISTMAS TREE"),
    ("CULTURE", "TAYLOR SWIFT EXPLAINS WHY NO WEDDING-DRESS PHOTOS YET"),
    ("USA", "HOUSE PASSES BILL LETTING STATES SUE FOR EPSTEIN RECORDS"),

    ("USA", "SENATE DEMOCRATS RE-ELECT SCHUMER AS LEADER, 38-12"),
    ("EUROPE", "SARKOZY 5-YEAR JAIL TERM UPHELD ON APPEAL IN PARIS"),
    ("USA", "COLOM WINS MISSISSIPPI SENATE SEAT, FIRST BLACK SENATOR SINCE 1874"),
]

# Map fronts: (lon, lat, label, label dx, label dy)
FRONTS = [
    (-97, 31, "FORT HOOD", -34, 10),
    (-90, 15, "GUATEMALA", -30, 12),
    (-67, 10, "CARACAS", -8, 12),
    (0, 51, "LONDON", -10, -13),
    (2, 49, "PARIS", 8, 8),
    (30, 50, "KYIV", -8, -13),
    (43, 54, "SAROV", 8, -13),
    (34, 31, "GAZA", 10, 2),
    (56, 26, "HORMUZ", -16, 12),
    (141, -4, "PAPUA", -44, -10),
]

# Land masses as (lon0, lat0, lon1, lat1) rectangles, rough equirectangular.
LAND_RECTS = [
    (-168, 70, -60, 50), (-125, 50, -66, 25), (-105, 25, -80, 8),
    (-80, 10, -35, -55),
    (-10, 70, 40, 36),
    (-18, 35, 50, -35),
    (40, 75, 180, 45), (60, 45, 140, 10),
    (113, -12, 154, -38),
]


# ---------------------------------------------------------------- scenes
def scene_court(c, x, y, w, h):
    c.rect(x, y, w, h, bytes((44, 62, 80)))
    c.rect(x, y + h - 14, w, 14, bytes((120, 120, 110)))
    c.rect(x + 20, y + 16, w - 40, 6, bytes((236, 240, 241)))
    for i in range(4):
        cx = x + 34 + i * 52
        c.rect(cx, y + 22, 10, h - 36, bytes((236, 240, 241)))
    c.rect(x + 14, y + h - 22, w - 28, 8, bytes((236, 240, 241)))
    c.vline(x + w - 22, y + 8, 34, bytes((200, 200, 190)))
    c.rect(x + w - 22, y + 8, 16, 10, bytes((192, 57, 43)))


def scene_blast(c, x, y, w, h):
    c.rect(x, y, w, h, bytes((146, 43, 33)))
    cx, cy = x + w // 2, y + 30
    for dx, dy in ((0, -22), (16, -16), (22, 0), (16, 16),
                   (0, 22), (-16, 16), (-22, 0), (-16, -16)):
        c.rect(cx + dx - 3, cy + dy - 3, 7, 7, bytes((243, 156, 18)))
    c.circle(cx, cy, 12, bytes((244, 197, 66)))
    c.circle(cx, cy, 6, bytes((255, 255, 255)))
    c.rect(x + 16, y + h - 22, 60, 22, bytes((40, 40, 40)))
    c.rect(x + 90, y + h - 16, 50, 16, bytes((40, 40, 40)))
    c.rect(x + 150, y + h - 26, 10, 26, bytes((40, 40, 40)))
    c.rect(x + 170, y + h - 20, 10, 20, bytes((40, 40, 40)))


def scene_papua(c, x, y, w, h):
    c.rect(x, y, w, h, bytes((30, 132, 73)))
    c.circle(x + 110, y + 36, 26, bytes((88, 180, 110)))
    c.rect(x + 60, y + 30, 100, 14, bytes((88, 180, 110)))
    fx, fy = x + 150, y + 22
    c.rect(fx - 3, fy, 7, 18, bytes((243, 156, 18)))
    c.rect(fx - 6, fy + 8, 13, 12, bytes((230, 126, 34)))
    c.rect(fx - 1, fy - 6, 3, 8, bytes((244, 197, 66)))
    c.rect(x + 30, y + 52, w - 60, 3, bytes((20, 90, 50)))


def scene_ship(c, x, y, w, h):
    c.rect(x, y, w, h, bytes((26, 82, 118)))
    c.circle(x + w - 36, y + 16, 9, bytes((244, 197, 66)))
    c.rect(x + 30, y + 34, 150, 12, bytes((220, 60, 40)))
    c.rect(x + 46, y + 46, 130, 10, bytes((40, 50, 60)))
    c.rect(x + 60, y + 22, 26, 12, bytes((46, 134, 193)))
    c.rect(x + 92, y + 22, 26, 12, bytes((39, 174, 96)))
    c.rect(x + 124, y + 22, 26, 12, bytes((243, 156, 18)))
    for wy in (58, 64):
        for wx in range(x + 8, x + w - 8, 18):
            c.rect(wx, y + wy, 10, 2, bytes((174, 214, 241)))


SCENES = {"court": scene_court, "blast": scene_blast,
          "papua": scene_papua, "ship": scene_ship}


# ---------------------------------------------------------------- layout
def draw_masthead(c):
    c.rect(0, 0, W, 84, NAVY)
    c.text_center(6, "THE WORLD", 5, WHITE)
    c.text_center(44, "SATURDAY 5 DECEMBER 2026", 3, GOLD)
    c.text_center(70, "42 STORIES FROM 6 CONTINENTS - ONE DAY", 1,
                 bytes((200, 205, 215)))
    c.rect(0, 84, W, 3, GOLD)


def draw_leads(c):
    xs = [16, 272, 528, 784]
    for (kicker, headline, body, scene), x in zip(LEADS, xs):
        SCENES[scene](c, x, 92, 244, 62)
        c.rect(x, 154, 244, 2, GOLD)
        c.text(x, 160, kicker, 1, RED)
        lines = wrap(headline, 20)
        yy = 174
        for ln in lines[:3]:
            c.text(x, yy, ln, 2, INK)
            yy += 16
        blines = wrap(body, 40)
        yy = 226
        for ln in blines[:4]:
            c.text(x, yy, ln, 1, bytes((70, 70, 70)))
            yy += 8
    c.rect(16, 262, 992, 2, NAVY)


def draw_map(c):
    c.text(16, 270, "THE DAY ON THE MAP", 2, NAVY)
    right = "TEN FRONTS"
    c.text(W - 16 - text_width(right, 1), 274, right, 1, RED)
    mx0, my0, mw, mh = 16, 288, 992, 80

    def ll(lon, lat):
        return (mx0 + int((lon + 180) / 360 * mw),
                my0 + int((75 - lat) / 130 * mh))

    c.rect(mx0, my0, mw, mh, OCEAN)
    for lon0, lat0, lon1, lat1 in LAND_RECTS:
        ax, ay = ll(lon0, lat0)
        bx, by = ll(lon1, lat1)
        c.rect(ax, ay, bx - ax, by - ay, LAND)
    for lon, lat, label, dx, dy in FRONTS:
        px, py = ll(lon, lat)
        c.circle(px, py, 5, WHITE)
        c.circle(px, py, 3, DOT)
        lx, ly = px + dx, py + dy
        lw = text_width(label, 1)
        c.rect(lx - 2, ly - 1, lw + 4, 9, PAPER)
        c.text(lx, ly, label, 1, NAVY)
    c.rect(mx0, my0, mw, 1, NAVY)
    c.rect(mx0, my0 + mh - 1, mw, 1, NAVY)
    c.rect(16, 372, 992, 2, NAVY)


def draw_grid(c):
    c.text(16, 380, "MORE OF THE DAY", 1, RED)
    right = "38 STORIES"
    c.text(W - 16 - text_width(right, 1), 380, right, 1, RED)
    assert len(GRID) == 38
    for i, (region, headline) in enumerate(GRID):
        col = i // 19
        row = i % 19
        x = 16 + col * 512
        y = 394 + row * 32
        color = bytes(REGION_COLORS[region])
        c.rect(x, y + 2, 9, 9, color)
        lines = wrap(region + " - " + headline, 38)
        assert len(lines) <= 2, (region, headline, lines)
        c.text(x + 14, y, lines[0], 2, INK)
        if len(lines) > 1:
            c.text(x + 14, y + 16, lines[1], 2, INK)


def draw_footer(c):
    c.rect(16, 1006, 992, 1, NAVY)
    c.text_center(1012,
                  "DATE CHECK: SATURDAY 5 DECEMBER 2026 - SOURCES: REUTERS, AP, "
                  "BBC, USA TODAY, ICC, TNT SPORTS",
                  1, bytes((90, 90, 90)))


def build():
    c = Canvas(W, H, PAPER)
    draw_masthead(c)
    draw_leads(c)
    draw_map(c)
    draw_grid(c)
    draw_footer(c)
    return c


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"), build())


if __name__ == "__main__":
    main()
