# Icone delle unità e bandiere per TripleA
import math, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

MAP = "/home/claude/dist/first_balkan_war/map/"
S = 4 * 48  # supercampionamento
def P(x, y): return (x * S / 100.0, y * S / 100.0)

NATIONS = {
 "Bulgaria":   (63, 143, 63),
 "Serbia":     (44, 76, 156),
 "Montenegro": (150, 112, 52),
 "Greece":     (88, 168, 224),
 "Ottomans":   (178, 38, 42),
 "Romania":    (226, 124, 34),
 "Italy":     (84, 120, 108),
}
CREAM = (248, 242, 224); INK = (28, 22, 18)

class Sil:
    """Disegna una sagoma su una maschera; 'cut' rimuove (finestre, porte)."""
    def __init__(self):
        self.m = Image.new("L", (S, S), 0); self.d = ImageDraw.Draw(self.m)
        self.cut = Image.new("L", (S, S), 0); self.dc = ImageDraw.Draw(self.cut)
    def poly(self, pts, cut=False): (self.dc if cut else self.d).polygon([P(*p) for p in pts], fill=255)
    def rect(self, x0, y0, x1, y1, cut=False, r=0):
        d = self.dc if cut else self.d
        if r: d.rounded_rectangle([P(x0, y0), P(x1, y1)], radius=r * S / 100, fill=255)
        else: d.rectangle([P(x0, y0), P(x1, y1)], fill=255)
    def circ(self, x, y, r, cut=False): (self.dc if cut else self.d).ellipse([P(x - r, y - r), P(x + r, y + r)], fill=255)
    def ring(self, x, y, r, w):
        self.circ(x, y, r); self.circ(x, y, r - w, cut=True)
    def line(self, pts, w, cut=False): (self.dc if cut else self.d).line([P(*p) for p in pts], fill=255, width=int(w * S / 100), joint="curve")
    def mask(self):
        from PIL import ImageChops
        return ImageChops.subtract(self.m, self.cut)

def soldier(s, hat="kepi"):
    s.circ(50, 22, 7.5)
    if hat == "kepi":
        s.poly([(42, 19), (58, 19), (57, 10), (44, 10)]); s.poly([(55, 18), (66, 21), (55, 21)])
    s.poly([(41, 31), (59, 31), (62, 58), (39, 58)])
    s.poly([(40, 57), (49, 57), (47, 88), (39, 88)]); s.poly([(51, 57), (60, 57), (66, 88), (57, 88)])
    s.poly([(38, 86), (48, 86), (49, 91), (36, 91)]); s.poly([(56, 86), (66, 86), (69, 91), (56, 91)])

def u_fanteria(s):
    soldier(s)
    s.line([(28, 72), (64, 12)], 6.5)              # fucile
    s.poly([(60, 16), (72, 0), (68, 19)])           # baionetta
    s.poly([(56, 33), (61, 35), (44, 52), (40, 49)])  # braccio
    s.rect(26, 66, 34, 76, r=1)                     # calcio

def u_redif(s):
    # fez, cappotto lungo, fucile verticale senza baionetta
    s.poly([(43, 16), (57, 16), (55, 5), (45, 5)]); s.line([(55, 6), (62, 14)], 2)
    s.circ(50, 23, 7.5)
    s.poly([(40, 31), (60, 31), (69, 76), (31, 76)])
    s.poly([(39, 75), (47, 75), (46, 89), (38, 89)]); s.poly([(53, 75), (61, 75), (63, 89), (55, 89)])
    s.line([(74, 26), (74, 88)], 4.5); s.rect(70, 78, 78, 90, r=1)
    s.poly([(59, 36), (63, 39), (73, 50), (70, 54)])
    # gallone della riserva
    s.poly([(42, 46), (50, 52), (58, 46), (58, 50), (50, 56), (42, 50)], cut=True)

def u_artiglieria(s):
    s.line([(40, 66), (8, 86)], 7)                 # coda dell'affusto
    s.poly([(34, 52), (92, 30), (95, 40), (40, 64)])  # canna
    s.rect(88, 32, 96, 43, r=1)
    s.poly([(30, 40), (46, 40), (48, 64), (30, 64)])  # scudo
    s.ring(40, 68, 21, 6)
    for a in range(0, 360, 45):
        r = math.radians(a); s.line([(40, 68), (40 + 17 * math.cos(r), 68 + 17 * math.sin(r))], 3)
    s.circ(40, 68, 5)

def u_cavalleria(s):
    s.poly([(24, 50), (74, 48), (78, 62), (70, 70), (30, 70), (22, 62)])  # corpo
    s.poly([(66, 52), (76, 28), (86, 30), (80, 56)])                       # collo
    s.poly([(76, 24), (94, 34), (92, 41), (80, 38)])                       # testa
    s.poly([(78, 25), (80, 18), (83, 26)])                                 # orecchio
    for a, b in [((30, 66), (24, 92)), ((40, 68), (42, 92)), ((62, 68), (56, 92)), ((72, 64), (80, 90))]:
        s.line([a, b], 5)
    s.poly([(24, 52), (8, 74), (14, 76), (28, 60)])                         # coda
    s.poly([(44, 26), (56, 26), (58, 50), (42, 50)])                       # cavaliere
    s.circ(50, 18, 6.5); s.poly([(44, 15), (56, 15), (55, 7), (45, 7)])
    s.line([(56, 34), (84, 6)], 3); s.poly([(80, 6), (88, 2), (84, 10)])  # sciabola
    s.poly([(42, 46), (48, 46), (44, 62), (38, 62)])                       # gamba

def u_mitragliatrice(s):
    for b in [(24, 92), (76, 92), (50, 92)]: s.line([(50, 64), b], 4.5)
    s.rect(24, 44, 80, 58, r=6)                    # camicia di raffreddamento
    s.rect(80, 48, 96, 54)                          # canna
    s.rect(10, 40, 28, 62, r=2)                     # culatta
    s.line([(10, 51), (2, 46)], 4); s.line([(10, 51), (2, 58)], 4)
    s.poly([(52, 20), (64, 22), (64, 66), (52, 64)])  # scudo
    s.rect(30, 58, 36, 66)                          # nastro
    for x in range(30, 80, 9): s.rect(x, 47, x + 4, 55, cut=True)

def rails(s, y=88):
    s.rect(2, y, 98, y + 3)
    for x in range(4, 98, 10): s.rect(x, y + 3, x + 5, y + 7)

def u_treno(s):
    s.rect(14, 40, 66, 66, r=10)                    # caldaia
    s.rect(62, 26, 90, 70); s.rect(58, 21, 94, 27, r=2)
    s.rect(68, 32, 84, 44, cut=True)                # finestrino
    s.rect(22, 22, 32, 42); s.poly([(17, 15), (37, 15), (33, 23), (21, 23)])  # camino
    s.circ(46, 38, 6)                               # duomo
    s.poly([(2, 74), (14, 58), (14, 76)])           # spartineve
    for x, r in [(26, 9.5), (48, 9.5), (76, 8)]:
        s.ring(x, 76, r, 3.5); s.circ(x, 76, 2.5)
    s.line([(26, 76), (48, 76)], 3)
    rails(s)

def u_treno_corazzato(s):
    s.poly([(6, 72), (94, 72), (86, 38), (14, 38)])    # cassa battleship
    s.rect(32, 22, 64, 40, r=5)                         # torretta
    s.poly([(58, 26), (96, 16), (97, 22), (60, 33)])    # cannone
    for x in range(20, 84, 8): s.circ(x, 46, 1.6, cut=True)
    for x in range(20, 84, 8): s.circ(x, 64, 1.6, cut=True)
    s.rect(22, 52, 78, 57, cut=True)                     # feritoia
    for x in (18, 36, 64, 82): s.ring(x, 79, 7, 3); s.circ(x, 79, 2.2)
    rails(s)

def u_fortezza(s):
    s.rect(8, 44, 92, 88)
    for x in range(8, 92, 14): s.rect(x, 34, x + 8, 45)
    s.rect(34, 18, 66, 46)
    for x in range(34, 66, 10): s.rect(x, 10, x + 6, 19)
    s.rect(42, 64, 58, 88, cut=True); s.circ(50, 64, 8, cut=True)  # porta ad arco
    s.rect(46, 26, 54, 36, cut=True)                     # finestra
    for x in (18, 76): s.rect(x, 54, x + 6, 62, cut=True)
    s.line([(50, 10), (50, -2)], 2.5); s.poly([(50, -2), (66, 3), (50, 8)])

def waves(s, y=86):
    for x in range(0, 100, 16):
        s.d.arc([P(x, y), P(x + 16, y + 10)], 200, 340, fill=255, width=int(3 * S / 100))

def u_corazzata(s):
    s.poly([(2, 60), (98, 60), (90, 76), (12, 76)])     # scafo
    s.rect(30, 46, 70, 61, r=2)                         # sovrastruttura
    s.rect(38, 28, 46, 47); s.rect(54, 28, 62, 47)      # fumaioli
    s.line([(50, 8), (50, 46)], 3); s.rect(45, 12, 55, 19)
    s.rect(10, 51, 26, 61, r=3); s.line([(10, 54), (0, 52)], 3)   # torre prua
    s.rect(74, 51, 90, 61, r=3); s.line([(90, 54), (100, 52)], 3) # torre poppa
    for x in range(18, 86, 8): s.circ(x, 67, 1.6, cut=True)
    waves(s)

def u_incrociatore(s):
    s.poly([(6, 64), (96, 64), (88, 74), (14, 74)])
    s.rect(30, 54, 72, 65, r=2)
    for x in (36, 46, 56): s.rect(x, 36, x + 5, 55)
    s.line([(26, 22), (26, 55)], 2); s.line([(74, 24), (74, 55)], 2)
    s.rect(12, 57, 24, 65, r=2); s.line([(12, 60), (2, 58)], 2.5)
    waves(s)

def u_torpediniera(s):
    s.poly([(4, 60), (98, 60), (88, 72), (14, 72)])
    s.rect(22, 48, 40, 61, r=1); s.rect(48, 34, 57, 61)
    s.line([(70, 30), (70, 61)], 2.5)
    s.rect(64, 54, 86, 59)                              # tubo lanciasiluri
    s.poly([(20, 80), (74, 80), (82, 83), (74, 86), (20, 86)])  # siluro
    s.poly([(14, 77), (21, 83), (14, 89)])

def u_trasporto(s):
    s.poly([(4, 52), (96, 52), (90, 78), (12, 78)])
    s.rect(58, 36, 78, 53, r=1); s.rect(64, 20, 72, 37)
    s.circ(70, 13, 5); s.circ(78, 8, 6); s.circ(88, 5, 6)  # fumo
    s.rect(12, 41, 26, 53); s.rect(28, 44, 42, 53)
    s.line([(30, 18), (46, 44)], 2.5); s.line([(30, 18), (30, 52)], 2.5)
    s.line([(46, 30), (46, 44)], 1.5)
    for x in range(14, 88, 10): s.circ(x, 62, 2, cut=True)
    waves(s)

def u_fabbrica(n):
    def f(s):
        s.rect(8, 56, 92, 90)
        for i in range(4): s.poly([(10 + i * 20, 56), (10 + i * 20, 42), (30 + i * 20, 56)])
        xs = [12, 30, 48, 66][:n]
        for i, x in enumerate(xs): s.rect(x, 24, x + 9, 50)
        for i, x in enumerate(xs): s.circ(x + 5, 17, 4)
        s.rect(40, 68, 60, 90, cut=True)
    return f

DRAW = {
 "infantry": u_fanteria, "redif": u_redif, "artillery": u_artiglieria, "cavalry": u_cavalleria,
 "machine_gun": u_mitragliatrice, "train": u_treno, "armoured_train": u_treno_corazzato,
 "fortress": u_fortezza, "battleship": u_corazzata, "cruiser": u_incrociatore,
 "torpedo_boat": u_torpediniera, "transport": u_trasporto,
 **{f"factory_{n}": u_fabbrica(n) for n in (1, 2, 3, 4)},
}
NAVAL = {"battleship", "cruiser", "torpedo_boat", "transport"}
RAIL = {"train", "armoured_train"}
STATIC = {"fortress", "factory_1", "factory_2", "factory_3", "factory_4"}

def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)

def token(unit, color):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    r = 18 if unit not in STATIC else 6
    # sfondo: tondo per le unità di terra, scudo per le navi, rettangolo per le opere fisse
    if unit in NAVAL:
        d.rounded_rectangle([P(3, 10), P(97, 97)], radius=10 * S / 100, fill=INK)
        d.rounded_rectangle([P(6, 13), P(94, 94)], radius=8 * S / 100, fill=shade(color, 0.78))
        d.rectangle([P(6, 78), P(94, 94)], fill=shade(color, 0.55))
    elif unit in STATIC:
        d.rectangle([P(3, 3), P(97, 97)], fill=INK)
        d.rectangle([P(6, 6), P(94, 94)], fill=shade(color, 0.85))
    else:
        d.ellipse([P(3, 3), P(97, 97)], fill=INK)
        d.ellipse([P(7, 7), P(93, 93)], fill=color)
        d.ellipse([P(11, 11), P(89, 89)], outline=shade(color, 1.25), width=int(1.6 * S / 100))
    s = Sil()
    # le sagome sono disegnate su una griglia 0-100 e poi ridotte al 72% dentro il gettone
    DRAW[unit](s)
    m = s.mask()
    k = 0.80 if unit not in NAVAL else 0.86
    m = m.resize((int(S * k), int(S * k)), Image.LANCZOS)
    full = Image.new("L", (S, S), 0); off = ((S - m.width) // 2, (S - m.height) // 2 + (4 if unit in NAVAL else 0))
    full.paste(m, off)
    outline = full.filter(ImageFilter.MaxFilter(9))
    img.paste(Image.new("RGBA", (S, S), INK + (255,)), (0, 0), outline)
    img.paste(Image.new("RGBA", (S, S), CREAM + (255,)), (0, 0), full)
    if unit.startswith("factory_"):
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(S * 0.2))
        dd = ImageDraw.Draw(img)
        dd.ellipse([P(64, 2), P(98, 36)], fill=INK); dd.ellipse([P(67, 5), P(95, 33)], fill=CREAM)
        dd.text(P(81, 20), unit[-1], font=f, fill=INK, anchor="mm")
    return img.resize((48, 48), Image.LANCZOS)

def flag(n, w, h):
    W_, H_ = w * 4, h * 4
    im = Image.new("RGB", (W_, H_)); d = ImageDraw.Draw(im)
    def hs(cols):
        for i, c in enumerate(cols): d.rectangle([0, i * H_ / len(cols), W_, (i + 1) * H_ / len(cols)], fill=c)
    def vs(cols):
        for i, c in enumerate(cols): d.rectangle([i * W_ / len(cols), 0, (i + 1) * W_ / len(cols), H_], fill=c)
    if n == "Bulgaria": hs([(255, 255, 255), (0, 150, 110), (214, 38, 18)])
    elif n == "Serbia": hs([(198, 54, 60), (12, 64, 118), (255, 255, 255)])
    elif n == "Romania": vs([(0, 43, 127), (252, 209, 22), (206, 17, 38)])
    elif n == "Italy":
        vs([(0, 146, 70), (255, 255, 255), (206, 43, 55)])
        d.rectangle([W_ * 0.42, H_ * 0.3, W_ * 0.58, H_ * 0.7], fill=(206, 43, 55), outline=(0, 70, 160), width=max(1, W_ // 60))
        d.rectangle([W_ * 0.48, H_ * 0.34, W_ * 0.52, H_ * 0.66], fill=(255, 255, 255)); d.rectangle([W_ * 0.44, H_ * 0.46, W_ * 0.56, H_ * 0.54], fill=(255, 255, 255))
    elif n == "Montenegro":
        d.rectangle([0, 0, W_, H_], fill=(255, 255, 255)); d.rectangle([W_ * 0.06, H_ * 0.09, W_ * 0.94, H_ * 0.91], fill=(200, 16, 46))
        d.ellipse([W_ * 0.4, H_ * 0.3, W_ * 0.6, H_ * 0.7], fill=(212, 175, 55))
    elif n == "Greece":
        hs([(13, 94, 175) if i % 2 == 0 else (255, 255, 255) for i in range(9)])
        cw, ch = W_ * 0.37, H_ * 5 / 9
        d.rectangle([0, 0, cw, ch], fill=(13, 94, 175))
        d.rectangle([cw * 0.4, 0, cw * 0.6, ch], fill=(255, 255, 255)); d.rectangle([0, ch * 0.4, cw, ch * 0.6], fill=(255, 255, 255))
    elif n == "Ottomans":
        d.rectangle([0, 0, W_, H_], fill=(200, 16, 36))
        cx, cy, r = W_ * 0.42, H_ * 0.5, H_ * 0.27
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255))
        r2 = r * 0.8; d.ellipse([cx - r2 + r * 0.3, cy - r2, cx + r2 + r * 0.3, cy + r2], fill=(200, 16, 36))
        sx, sy, sr = W_ * 0.62, H_ * 0.5, H_ * 0.13
        d.polygon([(sx + sr * math.cos(math.radians(a * 144 - 90 + 90)), sy + sr * math.sin(math.radians(a * 144 - 90 + 90))) for a in range(5)], fill=(255, 255, 255))
    d.rectangle([0, 0, W_ - 1, H_ - 1], outline=(30, 25, 20), width=max(2, W_ // 50))
    return im.resize((w, h), Image.LANCZOS)

if __name__ == "__main__":
    sheet = Image.new("RGBA", (60 * len(DRAW) + 10, 60 * len(NATIONS) + 10), (235, 228, 210, 255))
    for j, (nat, col) in enumerate(NATIONS.items()):
        os.makedirs(MAP + f"units/{nat}", exist_ok=True)
        for i, u in enumerate(DRAW):
            t = token(u, col); t.save(MAP + f"units/{nat}/{u}.png")
            sheet.paste(t, (10 + i * 60, 10 + j * 60), t)
        flag(nat, 32, 22).save(MAP + f"flags/{nat}.png")
        flag(nat, 66, 44).save(MAP + f"flags/{nat}_large.png")
        flag(nat, 18, 12).save(MAP + f"flags/{nat}_small.png")
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.LANCZOS).save("/home/claude/build/units_sheet.png")
    print("ok")
