# Fase 2: rendering dei tile, poligoni e file di posizionamento TripleA
import json, math, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
from shapely.geometry import shape, Polygon, Point, LineString, box
import rasterio.features
from affine import Affine

B = "/home/claude/build/"; D = "/home/claude/data/"
MAP = "/home/claude/dist/first_balkan_war/map/"
shutil.rmtree("/home/claude/dist", ignore_errors=True)
for sub in ["baseTiles", "reliefTiles", "games", "units", "flags"]:
    os.makedirs(MAP + sub, exist_ok=True)

g = json.load(open(B + "geo.json"))
W, H = g["W"], g["H"]; LON0, LAT1, KX, KY = g["LON0"], g["LAT1"], g["KX"], g["KY"]
TID = g["TID"]; INV = {v: k for k, v in TID.items()}
LANDN, SEAN = g["LAND"], g["SEA"]
label = np.load(B + "label.npy"); land = np.load(B + "land.npy"); lakes = np.load(B + "lakes.npy")
macro = np.load(B + "macro.npy")
water = ~land
def px(lon, lat): return ((lon - LON0) * KX, (LAT1 - lat) * KY)

FONT = "/usr/share/fonts/truetype/dejavu/"
def font(name, size): return ImageFont.truetype(FONT + name, size)

IMPASS = {"Bosnia", "Herzegovina-Dalmatia", "Banat"}
imp_mask = np.isin(label, [TID[n] for n in IMPASS])
game_land = land & (label > 0) & ~imp_mask
deco = land & (label == 0)

# ---------- rilievo ----------
src = Image.open(D + "shadedrelief.jpg")
s = 30.0
x0, x1 = (LON0 + 180) * s, (LON0 + W / KX + 180) * s
y0, y1 = (90 - LAT1) * s, (90 - (LAT1 - H / KY)) * s
rel = src.transform((W, H), Image.EXTENT, (x0, y0, x1, y1), Image.BICUBIC)
R = np.asarray(rel).astype(np.float32) / 255.0
R = ndimage.gaussian_filter(R, (3.0, 3.0, 0))
L = R @ np.array([0.3, 0.55, 0.15], np.float32)
rng = np.random.default_rng(7)
grain = ndimage.gaussian_filter(rng.normal(size=(H, W)).astype(np.float32), 0.8)
grain2 = ndimage.gaussian_filter(rng.normal(size=(H, W)).astype(np.float32), 2.5)
# quota stimata dalla tinta altimetrica (rosso - verde), indipendente dall'ombreggiatura originale
E = R[..., 0] - R[..., 1]
E = np.where(land, E, -0.2)
E = ndimage.gaussian_filter(E, 4.5)
elev = np.clip((E + 0.13) / 0.22, 0, 1)
elev[water] = 0
Z = 70.0
gy, gx = np.gradient(ndimage.gaussian_filter(elev, 3.0) * Z)
az, alt = math.radians(315), math.radians(42)
slope = np.arctan(np.hypot(gx, gy)); aspect = np.arctan2(-gx, gy)
hs = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
Lfill = np.where(land, L, L[land].mean())
det = ndimage.gaussian_filter(Lfill, 1.2) - ndimage.gaussian_filter(Lfill, 10)
det /= (np.percentile(np.abs(det[land]), 95) + 1e-6)
relief_k = np.clip((elev - 0.08) * 3.0, 0.12, 1.0)
shade = 1.0 + 1.0 * (hs - np.sin(alt)) * relief_k + 0.10 * det * np.clip(elev * 1.5, 0, 1)
shade = np.clip(shade, 0.55, 1.4)
shade[water] = 1

# ---------- base ----------
dist = ndimage.distance_transform_edt(water).astype(np.float32)
t = np.clip(dist / 140.0, 0, 1) ** 0.55
shallow = np.array([0.73, 0.84, 0.85]); deep = np.array([0.40, 0.58, 0.68])
sea = shallow * (1 - t[..., None]) + deep * t[..., None]
sea += (grain2 * 0.012)[..., None]
for d0 in (10, 32, 70):  # linee batimetriche
    ring = np.abs(dist - d0) < 0.9
    sea[ring & water] = sea[ring & water] * 0.88 + 0.12
paper = np.array([0.90, 0.87, 0.78])
landc = R * shade[..., None]
gray = landc.mean(2, keepdims=True)
landc_deco = (gray * 0.55 + paper * 0.45) * 0.97
base = np.where(water[..., None], sea, landc)
base = np.where(deco[..., None] | imp_mask[..., None], landc_deco, base)
base = np.clip(base + (grain * 0.01)[..., None], 0, 1)

# ---------- rilievo (tile sovrapposti al colore del proprietario) ----------
relief = np.zeros((H, W, 4), np.float32)
tint_a = 0.32 * elev ** 1.3
tint = np.array([0.42, 0.31, 0.20], np.float32)
dark = shade < 1
sh_rgb = np.where(dark[..., None], 0.08, 1.0)
sh_a = np.where(dark, np.clip((1 - shade) * 1.3, 0, 0.7), np.clip((shade - 1) * 1.1, 0, 0.5))
out_a = sh_a + tint_a * (1 - sh_a)
out_rgb = (sh_rgb * sh_a[..., None] + tint * (tint_a * (1 - sh_a))[..., None]) / np.maximum(out_a, 1e-6)[..., None]
relief[..., :3] = out_rgb; relief[..., 3] = out_a
relief[..., 3] = np.maximum(relief[..., 3], 0.05 + 0.02 * grain)
relief[~(game_land)] = 0

def put(mask, rgb, alpha):
    a = np.clip(alpha if np.ndim(alpha) else np.full(mask.shape, alpha, np.float32), 0, 1) * mask
    for i in range(3):
        relief[..., i] = relief[..., i] * (1 - a) + rgb[i] * a
    relief[..., 3] = relief[..., 3] * (1 - a) + a

def soft(mask, sigma=0.7):
    return np.clip(ndimage.gaussian_filter(mask.astype(np.float32), sigma) * 1.6, 0, 1)

# austria e zone fuori gioco: tratteggio
yy, xx = np.mgrid[0:H, 0:W]
hatch = ((xx + yy) % 22 < 2)
put(imp_mask & hatch, (0.35, 0.33, 0.30), 0.35)

# laghi
lake_edge = lakes & ~ndimage.binary_erosion(lakes, iterations=2)
put(lakes, tuple(shallow * 0.97), 1.0)
put(soft(lake_edge, 0.6) > 0.3, (0.25, 0.38, 0.48), 0.8)

# fiumi principali
rivers = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(rivers)
RIVER_KEEP = {"Danube", "Sava", "Morava", "Velika Morava", "Juzna Morava", "Vardar", "Struma", "Maritsa", "Evros", "Mesta", "Iskar", "Olt", "Jiu", "Siret", "Drin", "Drina", "Aliakmon", "Pinios", "Achelous", "Ergene", "Tundzha", "Arges", "Ialomita", "Ibar", "Timok", "Seman", "Vjose", "Buyuk Menderes", "Gediz", "Sakarya", "Yantra", "Osam", "Vit", "Ogosta", "Lom", "Bistrita", "Prut", "Kamchia"}
for f in json.load(open(D + "ne_10m_rivers_lake_centerlines.geojson"))["features"]:
    pr = f["properties"]; geom = shape(f["geometry"])
    if not geom.intersects(box(LON0 - 1, LAT1 - H / KY - 1, LON0 + W / KX + 1, LAT1 + 1)): continue
    nm = (pr.get("name") or "")
    rank = pr.get("scalerank", 10)
    if not (rank <= 6 or any(k.lower() in nm.lower() for k in RIVER_KEEP)): continue
    width = 5 if "Danube" in nm else (3 if rank <= 5 else 2)
    lines = [geom] if geom.geom_type == "LineString" else list(geom.geoms)
    for ln in lines:
        dr.line([px(*c[:2]) for c in ln.coords], fill=255, width=width, joint="curve")
riv = np.asarray(rivers.filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255
riv[~land] = 0
put(riv > 0.05, (0.30, 0.47, 0.62), np.clip(riv * 1.1, 0, 0.9))

# bordi
def edges(lab, cond):
    e = np.zeros(lab.shape, bool)
    d1 = (lab[:, 1:] != lab[:, :-1]) & cond[:, 1:] & cond[:, :-1]
    d2 = (lab[1:, :] != lab[:-1, :]) & cond[1:, :] & cond[:-1, :]
    e[:, 1:] |= d1; e[:, :-1] |= d1; e[1:, :] |= d2; e[:-1, :] |= d2
    return e
terr_edge = edges(label, land)
state_edge = edges(np.where(land, macro.view(np.uint32).reshape(H, W), 0), land & (label > 0))
coast = land & ndimage.binary_dilation(water, iterations=1)
sea_edge = edges(label, water)
put(soft(terr_edge, 0.5) > 0.2, (0.28, 0.20, 0.12), soft(terr_edge, 0.5) * 0.75)
st = ndimage.binary_dilation(state_edge, iterations=1)
put(soft(st, 0.7) > 0.15, (0.35, 0.08, 0.08), soft(st, 0.7) * 0.85)
put(soft(coast, 0.6) > 0.15, (0.16, 0.22, 0.28), soft(coast, 0.6) * 0.9)
dash = ((xx // 7 + yy // 7) % 2 == 0)
put(sea_edge & dash, (1, 1, 1), 0.55)

# segni sui guadi del Danubio (punti di attraversamento)
for lon, lat in [(25.97, 43.88), (22.9, 44.0), (22.6, 44.25), (27.3, 44.05)]:
    x, y = px(lon, lat); r = 9
    m = (xx - x) ** 2 + (yy - y) ** 2 < r * r
    put(m & ((xx - x) ** 2 + (yy - y) ** 2 > (r - 3) ** 2), (0.1, 0.1, 0.1), 0.85)


# ---------- poligoni ----------
from shapely.geometry import shape as shp
polys = {}
for geom, val in rasterio.features.shapes(label.astype(np.int32), mask=label > 0, connectivity=4, transform=Affine.identity()):
    n = INV[int(val)]
    p = Polygon(geom["coordinates"][0]).simplify(0.9, preserve_topology=True)
    if p.area < (25 if n in SEAN else 60): continue
    polys.setdefault(n, []).append(p)
for n in polys: polys[n].sort(key=lambda p: -p.area)

cities = json.load(open(B + "cities.json"))
SEA_CENTER = {"North Adriatic": (17.9, 42.45), "South Adriatic": (18.75, 41.3), "Ionian Sea": (19.3, 38.4),
  "South Aegean": (24.6, 36.3), "Central Aegean": (24.95, 39.1), "North Aegean": (24.4, 40.25), "Sea of Rhodes": (27.9, 35.75),
  "Eastern Mediterranean": (30.4, 35.9), "Dardanelles": (26.33, 40.08), "Sea of Marmara": (28.2, 40.72),
  "South Black Sea": (29.8, 41.55), "West Black Sea": (30.2, 43.4)}
centers, names_pt = {}, {}
for n, ps in polys.items():
    main = ps[0]
    if n in cities:
        c = Point(px(*cities[n]))
        if not main.contains(c): c = main.representative_point()
    else:
        c = main.centroid if main.contains(main.centroid) else main.representative_point()
        if n in SEA_CENTER:
            q = Point(px(*SEA_CENTER[n]))
            c = q if any(p.contains(q) for p in ps) else main.exterior.interpolate(main.exterior.project(q))
    centers[n] = (c.x, c.y)

# ---------- ferrovie ----------
import xml.etree.ElementTree as ET
xmlroot = ET.parse("/home/claude/first_balkan_war.xml").getroot()
rail = set()
owner, prod, vcs, caps = {}, {}, set(), {}
for a in xmlroot.iter("attachment"):
    if a.get("name") == "territoryAttachment":
        opts = {o.get("name"): o.get("value") for o in a.iter("option")}
        n = a.get("attachTo")
        if "isImpassable" not in opts and "territoryEffect" not in opts: rail.add(n)
        if "victoryCity" in opts: vcs.add(n)
        if "capital" in opts: caps[n] = opts["capital"]
        prod[n] = int(opts.get("production", 0))
for o in xmlroot.iter("territoryOwner"): owner[o.get("territory")] = o.get("owner")
conn = [(c.get("t1"), c.get("t2")) for c in xmlroot.iter("connection")]
railimg = Image.new("L", (W, H), 0); drl = ImageDraw.Draw(railimg)
for a, b in conn:
    if a in rail and b in rail and a in cities and b in cities:
        p1, p2 = centers[a], centers[b]
        drl.line([p1, p2], fill=255, width=4)
rl = np.asarray(railimg) > 0
ties = ((xx + yy) // 9) % 2 == 0
put(rl & land, (0.12, 0.10, 0.10), 0.55)
put(ndimage.binary_erosion(rl, iterations=1) & ties & land, (0.95, 0.93, 0.88), 0.85)

# punti città
for n, (cx, cy) in centers.items():
    if n in SEAN: continue
    r = 7 if n in caps else 5
    m = (xx - cx) ** 2 + (yy - cy) ** 2
    put(m < (r + 2) ** 2, (0.1, 0.08, 0.06), 0.9)
    put(m < r ** 2, (0.98, 0.96, 0.9), 1.0)

# ---------- scritte decorative (cartiglio, potenze fuori gioco) ----------
base_img = Image.fromarray((base * 255).astype(np.uint8))
db = ImageDraw.Draw(base_img)
def deco_text(lon, lat, txt, size, fill=(95, 85, 70), rot=0):
    x, y = px(lon, lat)
    f = font("DejaVuSerif-Italic.ttf" if os.path.exists(FONT + "DejaVuSerif-Italic.ttf") else "DejaVuSerif.ttf", size)
    t = Image.new("RGBA", (int(size * len(txt) * 0.75) + 20, size * 2), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((10, size // 3), txt, font=f, fill=fill + (230,))
    t = t.rotate(rot, expand=True, resample=Image.BICUBIC)
    base_img.paste(t, (int(x - t.width / 2), int(y - t.height / 2)), t)
deco_text(18.2, 41.0, "KINGDOM OF ITALY", 34, rot=-48)
deco_text(29.2, 46.05, "RUSSIAN EMPIRE", 36)
deco_text(20.0, 46.0, "AUSTRIA-UNGHERIA", 46)
deco_text(18.0, 44.55, "Bosnia", 30)
# cartiglio
cx0, cy0 = px(17.3, 35.75)
cw, ch = 700, 250
car = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); dc = ImageDraw.Draw(car)
dc.rounded_rectangle((4, 4, cw - 5, ch - 5), 18, fill=(238, 228, 200, 235), outline=(80, 55, 35, 255), width=5)
dc.rounded_rectangle((16, 16, cw - 17, ch - 17), 12, outline=(80, 55, 35, 255), width=2)
dc.text((cw // 2, 78), "FIRST BALKAN WAR", font=font("DejaVuSerif-Bold.ttf", 38), fill=(70, 30, 25), anchor="mm")
dc.text((cw // 2, 138), "October 1912 – May 1913", font=font("DejaVuSerif.ttf", 30), fill=(60, 45, 35), anchor="mm")
# scala in km
km = 100; pxkm = KY / 111.0 * km
x0s = cw // 2 - pxkm / 2
for i in range(4):
    dc.rectangle((x0s + i * pxkm / 4, 180, x0s + (i + 1) * pxkm / 4, 192), fill=(60, 45, 35) if i % 2 == 0 else (238, 228, 200), outline=(60, 45, 35))
dc.text((x0s, 205), "0", font=font("DejaVuSerif.ttf", 20), fill=(60, 45, 35), anchor="mm")
dc.text((x0s + pxkm, 205), "100 km", font=font("DejaVuSerif.ttf", 20), fill=(60, 45, 35), anchor="mm")
base_img.paste(car, (int(cx0), int(cy0)), car)
# rosa dei venti
rx, ry = px(18.7, 37.6); rs = 110
rose = Image.new("RGBA", (rs * 2 + 40, rs * 2 + 70), (0, 0, 0, 0)); dro = ImageDraw.Draw(rose)
c0 = (rs + 20, rs + 50)
for ang, ln, col in [(0, 1, (70, 30, 25)), (90, 1, (60, 45, 35)), (180, 1, (60, 45, 35)), (270, 1, (60, 45, 35)), (45, .55, (90, 75, 60)), (135, .55, (90, 75, 60)), (225, .55, (90, 75, 60)), (315, .55, (90, 75, 60))]:
    a = math.radians(ang); L_ = rs * ln; wdt = 16 * ln
    tip = (c0[0] + L_ * math.sin(a), c0[1] - L_ * math.cos(a))
    l1 = (c0[0] + wdt * math.cos(a), c0[1] + wdt * math.sin(a)); l2 = (c0[0] - wdt * math.cos(a), c0[1] - wdt * math.sin(a))
    dro.polygon([tip, l1, c0], fill=col + (235,)); dro.polygon([tip, l2, c0], fill=(238, 228, 200, 235), outline=col + (235,))
dro.ellipse((c0[0] - 10, c0[1] - 10, c0[0] + 10, c0[1] + 10), fill=(238, 228, 200, 255), outline=(60, 45, 35, 255), width=3)
dro.text((c0[0], 22), "N", font=font("DejaVuSerif-Bold.ttf", 34), fill=(70, 30, 25), anchor="mm")
base_img.paste(rose, (int(rx - c0[0]), int(ry - c0[1])), rose)

# ---------- salvataggio tile ----------
relief_img = Image.fromarray((np.clip(relief, 0, 1) * 255).astype(np.uint8), "RGBA")
T = 256
for ty in range(math.ceil(H / T)):
    for tx in range(math.ceil(W / T)):
        b = (tx * T, ty * T, min(W, (tx + 1) * T), min(H, (ty + 1) * T))
        bt = Image.new("RGB", (T, T), (0, 0, 0)); bt.paste(base_img.crop(b), (0, 0)); bt.save(MAP + f"baseTiles/{tx}_{ty}.png", optimize=True)
        rt = Image.new("RGBA", (T, T), (0, 0, 0, 0)); rt.paste(relief_img.crop(b), (0, 0)); rt.save(MAP + f"reliefTiles/{tx}_{ty}.png", optimize=True)
base_img.save(B + "base_full.png"); relief_img.save(B + "relief_full.png")
sm = base_img.resize((W // 13, H // 13), Image.LANCZOS)
sm.save(MAP + "smallMap.jpeg", quality=90)

# ---------- file di testo ----------
def fmt(p): return f"({int(round(p[0]))},{int(round(p[1]))})"
with open(MAP + "polygons.txt", "w") as f:
    for n, ps in polys.items():
        f.write(n + "  " + "  ".join("<  " + " ".join(fmt(c) for c in list(p.exterior.coords)[:-1]) + "  >" for p in ps) + "\n")
with open(MAP + "centers.txt", "w") as f:
    for n, c in centers.items(): f.write(f"{n}  {fmt(c)}\n")

namep = {}
for n, (cx, cy) in centers.items():
    namep[n] = (cx, cy - 22) if n not in SEAN else (cx, cy)
with open(MAP + "name_place.txt", "w") as f:
    for n, c in namep.items(): f.write(f"{n}  {fmt(c)}\n")

US = 48 * 0.8; step = US + 3
places = {}
for n, ps in polys.items():
    main = ps[0]; cx, cy = centers[n]
    anchor = (cx, cy + 34) if n not in SEAN else (cx, cy + 30)
    nw = len(n) * 5.5 + 10
    pts = []
    for shrink in (US * 0.55, US * 0.25, 0):
        inner = main.buffer(-shrink) if shrink else main
        if inner.is_empty: continue
        minx, miny, maxx, maxy = inner.bounds
        j = 0
        y = anchor[1] - math.ceil((anchor[1] - miny) / (step * 0.87)) * step * 0.87
        while y <= maxy:
            off = (step / 2) if j % 2 else 0
            x = anchor[0] - math.ceil((anchor[0] - minx) / step) * step + off
            while x <= maxx:
                q = Point(x, y)
                near_name = abs(x - namep[n][0]) < nw + US / 2 and abs(y - namep[n][1]) < 22 + US / 2
                near_city = n not in SEAN and math.hypot(x - cx, y - cy) < US * 0.7
                if inner.contains(q) and not near_name and not near_city: pts.append((x, y))
                x += step
            y += step * 0.87; j += 1
        if len(pts) >= 3: break
    pts.sort(key=lambda p: math.hypot(p[0] - anchor[0], (p[1] - anchor[1]) * 1.3))
    pts = pts[:18] or [anchor]
    places[n] = [(x - US / 2, y - US / 2) for x, y in pts]  # TripleA: angolo in alto a sinistra
with open(MAP + "place.txt", "w") as f:
    for n, pts in places.items(): f.write(n + "  " + " ".join(fmt(p) for p in pts) + "\n")

with open(MAP + "capitols.txt", "w") as f:
    for n in caps: cx, cy = centers[n]; f.write(f"{n}  {fmt((cx - 52, cy - 8))}\n")
with open(MAP + "vc.txt", "w") as f:
    for n in vcs: cx, cy = centers[n]; f.write(f"{n}  {fmt((cx + 14, cy - 6))}\n")

json.dump(dict(centers=centers, namep=namep, places=places, owner=owner, prod=prod, caps=caps, vcs=sorted(vcs),
               polys={n: [list(p.exterior.coords) for p in ps] for n, ps in polys.items()}), open(B + "layout.json", "w"))
print("territories with polygons:", len(polys), "min places:", min(len(v) for v in places.values()))
small = sorted(places.items(), key=lambda kv: len(kv[1]))[:8]
print("tightest:", [(k, len(v)) for k, v in small])
