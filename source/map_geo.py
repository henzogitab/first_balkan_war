# Fase 1: geografia -> raster di territori, adiacenze, poligoni
import json, math, pickle
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree
from shapely.geometry import shape, box, Polygon, MultiPolygon
from shapely.ops import unary_union

D = "/home/claude/data/"
OUT = "/home/claude/build/"
import os; os.makedirs(OUT, exist_ok=True)

LON0, LON1, LAT0, LAT1 = 17.0, 31.5, 34.8, 46.2
KY = 300.0
KX = KY * math.cos(math.radians(40.5))
W = int(round((LON1 - LON0) * KX)); H = int(round((LAT1 - LAT0) * KY))
def px(lon, lat): return ((lon - LON0) * KX, (LAT1 - lat) * KY)
FRAME = box(LON0 - 0.5, LAT0 - 0.5, LON1 + 0.5, LAT1 + 0.5)
print("map", W, H)

def load(name):
    gj = json.load(open(D + name + ".geojson"))
    return gj["features"]

def rings(geom):
    polys = [geom] if geom.geom_type == "Polygon" else list(getattr(geom, "geoms", []))
    for p in polys:
        if p.geom_type != "Polygon" or p.is_empty: continue
        yield p.exterior.coords, [h.coords for h in p.interiors]

def raster_geoms(geoms, img=None, val=255, holes=True):
    img = img or Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    for g in geoms:
        g = g.intersection(FRAME)
        if g.is_empty: continue
        for ext, ints in rings(g):
            d.polygon([px(*c) for c in ext], fill=val)
            if holes:
                for h in ints: d.polygon([px(*c) for c in h], fill=0)
    return img

# ---------- terra ----------
land_geoms = [shape(f["geometry"]) for f in load("ne_10m_land")]
land_geoms = [g for g in land_geoms if g.intersects(FRAME)]
isl = [shape(f["geometry"]) for f in load("ne_10m_minor_islands")]
isl = [g for g in isl if g.intersects(FRAME)]
land = np.array(raster_geoms(land_geoms + isl)) > 0
lakes_g = [shape(f["geometry"]) for f in load("ne_10m_lakes") if shape(f["geometry"]).intersects(FRAME)]
lakes = np.array(raster_geoms(lakes_g)) > 0
land |= lakes  # i laghi stanno dentro i territori
print("land px", land.sum())

# ---------- paesi moderni ----------
CODES = {}
cimg = Image.new("L", (W, H), 0)
for f in load("ne_10m_admin_0_countries"):
    g = shape(f["geometry"])
    if not g.intersects(FRAME): continue
    nm = f["properties"]["ADMIN"]
    CODES[nm] = len(CODES) + 1
    raster_geoms([g], cimg, CODES[nm], holes=False)
country = np.array(cimg)
# riempi i buchi di terra senza paese con il paese piu vicino
miss = land & (country == 0)
if miss.any():
    idx = ndimage.distance_transform_edt(country == 0, return_distances=False, return_indices=True)
    country = country[idx[0], idx[1]]
INV = {v: k for k, v in CODES.items()}
print(sorted(CODES))

yy, xx = np.mgrid[0:H, 0:W]
rng = np.random.default_rng(1912)
def noise(scale, amp):
    g = rng.normal(size=(H // scale + 3, W // scale + 3))
    g = ndimage.gaussian_filter(g, 1.0)
    z = ndimage.zoom(g, scale, order=3)[:H, :W]
    return z / z.std() * amp
WX = noise(60, 18) + noise(15, 5); WY = noise(60, 18) + noise(15, 5)
LON = LON0 + (xx + 0.8 * WX) / KX; LAT = LAT1 - (yy + 0.8 * WY) / KY

def C(*names):
    m = np.zeros((H, W), bool)
    for n in names:
        if n in CODES: m |= country == CODES[n]
    return m

def interp(lon, pts):
    xs, ys = zip(*pts); return np.interp(lon, xs, ys)

# ---------- macro-regioni del 1912 ----------
# O ottomani, B, S, M, G, R, A austria, X decorativo
macro = np.full((H, W), "X", dtype="<U1")
macro[C("Turkey", "Albania", "North Macedonia", "Kosovo")] = "O"
bg = C("Bulgaria")
bg_ott = ((LAT < 42.12) & (LON < 23.62)) | ((LAT < 41.82) & (LON >= 23.62) & (LON < 26.1)) | ((LON > 27.2) & (LAT < 42.08))
macro[bg & ~bg_ott] = "B"; macro[bg & bg_ott] = "O"
sr = C("Republic of Serbia", "Serbia")
vojv = LAT > interp(LON, [(19.0, 44.80), (19.9, 44.80), (20.6, 44.84), (20.9, 44.72), (21.5, 44.75), (22.6, 44.6)])
sandzak = (LON < 20.75) & (LAT < 43.47) & (LON > 19.2)
presevo = (LAT < 42.47) & (LON < 22.05)
macro[sr] = "S"; macro[sr & vojv] = "A"; macro[sr & (sandzak | presevo) & ~vojv] = "O"
mn = C("Montenegro")
macro[mn] = "M"; macro[mn & (((LAT > 42.98) & (LON > 19.25)) | (LON > 19.82))] = "O"
gr = C("Greece")
line1881 = interp(LON, [(20.5, 39.05), (20.98, 39.05), (21.05, 39.3), (21.25, 39.55), (21.45, 39.75), (21.9, 39.85), (22.35, 39.95), (22.7, 39.98), (22.8, 39.6), (24.0, 39.6)])
macro[gr] = "G"; macro[gr & (LAT > line1881) & (LON < 27.5)] = "O"
ro = C("Romania")
carp = interp(LON, [(22.0, 44.65), (22.4, 44.72), (22.9, 45.3), (24.0, 45.45), (25.3, 45.5), (26.0, 45.62), (26.6, 46.05), (26.9, 47.0), (27.1, 48.0)])
macro[ro] = "R"; macro[ro & (LAT > carp) & (LON < 26.95)] = "A"
macro[C("Bosnia and Herzegovina", "Croatia", "Hungary", "Slovenia")] = "A"
macro[~land] = "-"

# ---------- semi dei territori: nome -> (macro, [(lon,lat),...]) ----------
SEEDS = {
 "Constantinople": ("O", [(28.97, 41.01), (28.75, 41.06), (29.0, 41.2), (28.85, 41.25), (28.6, 41.08), (28.62, 41.28)]),
 "Chatalja": ("O", [(28.25, 41.14), (28.1, 41.38), (27.95, 41.1)]),
 "Lule Burgas": ("O", [(27.36, 41.4), (27.85, 41.35)]),
 "Kirk Kilisse": ("O", [(27.22, 41.73), (27.75, 41.8), (28.1, 41.55)]),
 "Adrianople": ("O", [(26.55, 41.68), (26.4, 41.35)]),
 "Rodosto": ("O", [(27.5, 40.98), (26.9, 40.8)]),
 "Gallipoli": ("O", [(26.67, 40.41), (26.45, 40.25), (25.85, 40.18)]),
 "Dedeagach": ("O", [(25.87, 40.85), (26.15, 41.1), (25.55, 40.47)]),
 "Gumuljina": ("O", [(25.4, 41.12), (24.9, 41.14), (25.37, 41.65), (24.75, 41.6)]),
 "Kavala": ("O", [(24.4, 40.94), (24.15, 41.15), (24.7, 40.68)]),
 "Serres": ("O", [(23.55, 41.09), (23.4, 41.5), (23.1, 42.0), (23.75, 41.6)]),
 "Salonika": ("O", [(22.94, 40.64), (23.5, 40.3), (22.9, 41.0), (22.55, 40.25), (23.75, 40.8)]),
 "Shtip": ("O", [(22.19, 41.74), (22.64, 41.44), (22.4, 41.9)]),
 "Kumanovo": ("O", [(21.71, 42.13), (22.3, 42.2), (21.65, 42.3)]),
 "Skopje": ("O", [(21.43, 41.99), (20.97, 42.0), (21.77, 41.7)]),
 "Monastir": ("O", [(21.33, 41.03), (20.8, 41.1), (21.55, 41.35), (21.85, 40.95)]),
 "Kozani": ("O", [(21.79, 40.3), (22.2, 39.9), (21.27, 40.5), (21.43, 40.08)]),
 "Pristina": ("O", [(21.17, 42.66), (20.74, 42.21), (20.29, 42.66), (20.87, 42.89)]),
 "Novi Pazar": ("O", [(20.52, 43.14), (19.36, 43.36), (19.75, 43.03), (20.0, 43.27)]),
 "Scutari": ("O", [(19.51, 42.07), (19.65, 41.78), (19.9, 42.35), (20.25, 42.0)]),
 "Durazzo": ("O", [(19.45, 41.32), (19.82, 41.33)]),
 "Elbasan": ("O", [(20.08, 41.11), (20.4, 41.5)]),
 "Valona": ("O", [(19.49, 40.47), (19.95, 40.7), (19.55, 40.75)]),
 "Korce": ("O", [(20.78, 40.62), (20.6, 40.25)]),
 "Janina": ("O", [(20.85, 39.67), (20.75, 39.05), (20.75, 40.05), (20.0, 39.88), (20.14, 40.07)]),
 "Bursa": ("O", [(29.06, 40.18), (29.92, 40.77), (29.98, 40.14), (26.55, 40.05), (27.4, 40.3), (29.4, 41.05), (30.4, 40.6)]),
 "Smyrna": ("O", [(27.14, 38.42), (27.43, 38.61), (27.88, 39.65), (26.69, 39.32), (29.4, 38.68), (26.4, 39.65), (27.3, 37.75), (27.4, 37.45), (27.25, 37.6)]),
 "Aydin": ("O", [(27.85, 37.84), (28.36, 37.21), (29.09, 37.78), (27.43, 37.04)]),
 "Adalia": ("O", [(30.71, 36.9), (29.4, 36.55), (31.3, 36.75), (30.2, 37.3)]),
 "Konya": ("O", [(30.54, 38.76), (30.55, 37.76), (29.98, 39.42), (31.2, 38.2), (31.3, 39.6)]),
 "Lemnos": ("O", [(25.2, 39.9)]), "Lesbos": ("O", [(26.3, 39.2)]), "Chios": ("O", [(26.0, 38.4)]),
 "Sofia": ("B", [(23.32, 42.7), (23.55, 43.2), (24.05, 42.95)]),
 "Plovdiv": ("B", [(24.75, 42.15), (24.3, 42.2), (25.0, 41.95), (23.95, 41.95), (25.55, 41.95), (25.9, 41.85)]),
 "Stara Zagora": ("B", [(25.64, 42.42), (27.47, 42.5), (26.5, 42.48), (26.3, 42.7)]),
 "Kyustendil": ("B", [(22.69, 42.28), (23.12, 42.26), (23.5, 42.25)]),
 "Vidin": ("B", [(22.88, 43.99), (23.24, 43.82), (23.2, 43.4)]),
 "Ruse": ("B", [(25.97, 43.85), (25.62, 43.08), (25.35, 43.62), (24.62, 43.42), (25.3, 42.87), (24.2, 43.7)]),
 "Silistra": ("B", [(27.26, 44.12), (27.0, 43.85), (27.6, 43.75)]),
 "Varna": ("B", [(27.92, 43.21), (26.93, 43.27), (28.2, 43.45), (27.6, 42.95)]),
 "Belgrade": ("S", [(20.46, 44.8), (19.89, 44.27), (19.69, 44.7)]),
 "Kragujevac": ("S", [(20.91, 44.01), (20.35, 43.89), (20.69, 43.72), (19.84, 43.86)]),
 "Nis": ("S", [(21.9, 43.32), (22.59, 43.15), (21.33, 43.58), (21.59, 43.23)]),
 "Vranje": ("S", [(21.9, 42.55), (21.95, 43.0)]),
 "Negotin": ("S", [(22.53, 44.23), (22.29, 43.9), (21.4, 44.45), (21.8, 44.6)]),
 "Cetinje": ("M", [(18.92, 42.39), (18.95, 42.78), (19.1, 42.1), (18.6, 42.6)]),
 "Podgorica": ("M", [(19.26, 42.44), (19.52, 42.82), (19.79, 42.73), (19.2, 43.05)]),
 "Athens": ("G", [(23.73, 37.98), (23.6, 38.5), (22.43, 38.9), (23.3, 38.3), (22.5, 38.5), (24.1, 38.4), (23.0, 39.05)]),
 "Larissa": ("G", [(22.42, 39.64), (22.94, 39.36), (21.77, 39.55), (21.92, 39.36)]),
 "Arta": ("G", [(20.99, 39.16), (21.4, 38.62), (19.85, 39.62), (20.65, 38.75), (21.8, 39.0)]),
 "Patras": ("G", [(21.73, 38.25), (22.37, 37.51), (22.11, 37.04), (21.44, 37.67), (20.55, 38.25), (20.85, 37.78), (22.43, 37.07), (22.8, 37.57), (22.95, 36.25), (23.0, 37.85)]),
 "Crete": ("G", [(24.8, 35.3)]),
 "Bucharest": ("R", [(26.1, 44.43), (25.97, 43.95), (27.33, 44.2), (27.37, 44.56), (27.96, 45.27), (27.18, 45.7), (28.05, 45.43), (26.82, 45.15), (27.5, 46.0)]),
 "Ploiesti": ("R", [(26.02, 44.94), (25.46, 44.93), (24.87, 44.86), (25.05, 45.27)]),
 "Craiova": ("R", [(23.8, 44.32), (22.66, 44.63), (23.27, 45.04), (24.37, 45.1), (24.37, 44.43), (24.35, 44.11)]),
 "Dobruja": ("R", [(28.0, 44.75), (28.8, 45.18), (28.27, 44.4), (29.4, 45.1), (27.9, 44.15)]),
 "Constanta": ("R", [(28.63, 44.17), (28.5, 43.85)]),
 "Rhodes": ("I", [(28.0, 36.2)]),
 "Bosnia": ("A", [(17.8, 44.3), (18.4, 43.9), (19.0, 44.3), (17.4, 44.9)]),
 "Herzegovina-Dalmatia": ("A", [(17.8, 43.3), (17.2, 43.5), (18.1, 42.65)]),
 "Banat": ("A", [(21.0, 45.5), (19.5, 45.6), (23.5, 45.8), (25.5, 46.0), (18.5, 45.4), (20.0, 45.1), (22.2, 45.2)]),
}
SEA_SEEDS = {
 "North Adriatic": [(18.4, 42.3), (17.5, 42.7), (17.3, 43.0)],
 "South Adriatic": [(19.0, 41.5), (18.7, 41.0), (19.1, 40.9)],
 "Ionian Sea": [(19.3, 39.6), (20.2, 38.3), (21.0, 36.8), (18.0, 38.5), (18.0, 36.0), (20.5, 35.3), (22.3, 38.2), (21.5, 36.2)],
 "South Aegean": [(24.0, 36.8), (25.0, 35.9), (23.3, 36.1), (25.0, 34.9), (23.0, 35.0), (26.0, 36.5), (23.3, 37.4)],
 "Central Aegean": [(24.6, 38.6), (25.3, 39.0), (26.5, 38.6), (23.2, 39.15), (25.6, 38.1), (26.3, 39.6), (26.2, 37.9), (24.3, 37.9)],
 "North Aegean": [(23.6, 40.1), (24.8, 40.5), (25.6, 40.25), (24.3, 40.75), (26.4, 40.55), (22.8, 40.45)],
 "Sea of Rhodes": [(27.0, 37.25), (27.7, 36.6), (28.5, 36.2), (28.0, 35.3), (27.2, 35.6), (28.7, 35.0)],
 "Eastern Mediterranean": [(30.5, 36.4), (30.0, 35.5), (31.2, 35.4)],
 "Dardanelles": [(26.40, 40.12), (26.55, 40.28), (26.68, 40.40)],
 "Sea of Marmara": [(28.0, 40.7), (28.8, 40.75), (27.5, 40.6), (29.4, 40.72)],
 "South Black Sea": [(29.0, 41.45), (30.5, 41.5), (31.2, 41.7), (28.5, 41.75), (29.7, 41.9)],
 "West Black Sea": [(29.0, 42.8), (30.0, 43.8), (30.8, 44.5), (28.3, 42.4), (30.8, 42.9), (29.6, 45.0)],
}
LAND_NAMES = list(SEEDS); SEA_NAMES = list(SEA_SEEDS)
NAMES = LAND_NAMES + SEA_NAMES
TID = {n: i + 1 for i, n in enumerate(NAMES)}

# ---------- componenti di terra ----------
comp, ncomp = ndimage.label(land)
print("components", ncomp)


label = np.zeros((H, W), np.int32)
seed_comp = {}
for n, (mc, pts) in SEEDS.items():
    for lon, lat in pts:
        x, y = px(lon, lat); xi, yi = int(x), int(y)
        if not (0 <= xi < W and 0 <= yi < H): continue
        c = comp[yi, xi]
        if c == 0:  # semi in mare: aggancia alla terra piu vicina nel raggio di 25px
            ys, xs = np.nonzero(land[max(0, yi-25):yi+26, max(0, xi-25):xi+26])
            if len(ys):
                k = np.argmin((ys - min(25, yi))**2 + (xs - min(25, xi))**2)
                c = comp[max(0, yi-25) + ys[k], max(0, xi-25) + xs[k]]
        if c: seed_comp.setdefault(c, []).append((n, mc, x, y))

for c, seeds in seed_comp.items():
    cm = comp == c
    macros = {s[1] for s in seeds}
    groups = [(None, seeds)] if len(macros) == 1 else [(m, [s for s in seeds if s[1] == m]) for m in macros]
    for m, ss in groups:
        sel = cm if m is None else (cm & (macro == m))
        ys, xs = np.nonzero(sel)
        if not len(ys): continue
        tree = cKDTree([(s[2], s[3]) for s in ss])
        _, k = tree.query(np.column_stack([xs + WX[ys, xs], ys + WY[ys, xs]]))
        label[ys, xs] = [TID[ss[i][0]] for i in k]

# piccoli frammenti isolati di un territorio -> al vicino piu grande
def clean_fragments(label, names, min_px=400):
    for n in names:
        t = TID[n]
        lab, k = ndimage.label(label == t)
        if k <= 1: continue
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, k + 1))
        for i, s in enumerate(sizes, 1):
            if s < min_px and s < sizes.max():
                region = lab == i
                ring = ndimage.binary_dilation(region, iterations=2) & ~region & (label > 0) & (label != t) & land
                if ring.any():
                    vals, cnt = np.unique(label[ring], return_counts=True)
                    label[region] = vals[np.argmax(cnt)]
clean_fragments(label, LAND_NAMES)

# ---------- mari (distanza geodetica in acqua, a meta risoluzione) ----------
from skimage.graph import MCP_Geometric
water = ~land
w2 = water[::2, ::2]
cost = np.where(w2, 1.0, np.inf)
best = np.full(w2.shape, np.inf); slab = np.zeros(w2.shape, np.int32)
for n, pts in SEA_SEEDS.items():
    starts = []
    for lon, lat in pts:
        x, y = px(lon, lat); xi, yi = int(x / 2), int(y / 2)
        if not (0 <= xi < w2.shape[1] and 0 <= yi < w2.shape[0]): continue
        if not w2[yi, xi]:
            ys, xs = np.nonzero(w2[max(0, yi-20):yi+21, max(0, xi-20):xi+21])
            if not len(ys): print("seme di mare su terra", n, lon, lat); continue
            k = np.argmin((ys - min(20, yi))**2 + (xs - min(20, xi))**2)
            yi, xi = max(0, yi-20) + ys[k], max(0, xi-20) + xs[k]
        starts.append((yi, xi))
    m = MCP_Geometric(cost)
    cc, _ = m.find_costs(starts)
    upd = cc < best
    best[upd] = cc[upd]; slab[upd] = TID[n]
sfull = np.repeat(np.repeat(slab, 2, 0), 2, 1)[:H, :W]
sea_lab = np.where(water, sfull, 0)
miss = water & (sea_lab == 0)
if miss.any():
    idx = ndimage.distance_transform_edt(sea_lab == 0, return_distances=False, return_indices=True)
    sea_lab = np.where(water, sea_lab[idx[0], idx[1]], 0)
label = np.where(water, sea_lab, label)
for n in SEA_NAMES: pass
clean_fragments(label, SEA_NAMES, min_px=300)

# ---------- adiacenze ----------
def pairs(a, b):
    m = (a != b) & (a > 0) & (b > 0)
    p = np.stack([np.minimum(a[m], b[m]), np.maximum(a[m], b[m])], 1)
    u, c = np.unique(p, axis=0, return_counts=True)
    return {(int(x), int(y)): int(k) for (x, y), k in zip(u, c)}
adj = pairs(label[:, :-1], label[:, 1:])
for k, v in pairs(label[:-1, :], label[1:, :]).items(): adj[k] = adj.get(k, 0) + v
INVT = {v: k for k, v in TID.items()}
adj_named = sorted([(INVT[a], INVT[b], c) for (a, b), c in adj.items() if c >= 4])

np.save(OUT + "label.npy", label)
np.save(OUT + "land.npy", land); np.save(OUT + "lakes.npy", lakes)
np.save(OUT + "macro.npy", macro)
json.dump(dict(W=W, H=H, LON0=LON0, LAT1=LAT1, KX=KX, KY=KY, TID=TID, SEEDS={k: v[1] for k, v in SEEDS.items()},
               LAND=LAND_NAMES, SEA=SEA_NAMES, adj=adj_named), open(OUT + "geo.json", "w"))
json.dump({n: v[1][0] for n, v in SEEDS.items()}, open(OUT + "cities.json", "w"))
missing = [n for n in NAMES if not (label == TID[n]).any()]
print("territories without pixels:", missing)
print("adjacencies:", len(adj_named))
