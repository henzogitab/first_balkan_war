# Minimappa pulita: mare con profondità leggera, terre esterne neutre, coste nitide. Niente decorazioni.
import json, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
B = "/home/claude/build/"; MAP = "/home/claude/dist/first_balkan_war/map/"
g = json.load(open(B + "geo.json")); W, H = g["W"], g["H"]
land = np.load(B + "land.npy"); label = np.load(B + "label.npy")
TID = g["TID"]
SW = 300; SH = round(H * SW / W)
def down(a): return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((SW, SH), Image.LANCZOS)).astype(np.float32) / 255
landf = down(land.astype(np.float32))
dist = ndimage.distance_transform_edt(~land).astype(np.float32)
depth = down(np.clip(dist / 260, 0, 1))
# rilievo delle terre esterne, dalla luminosità del rilievo già calcolato
rel = np.asarray(Image.open(B + "relief_full.png").convert("RGBA")).astype(np.float32) / 255
base = np.asarray(Image.open(B + "base_full.png").convert("L")).astype(np.float32) / 255
lum = down(ndimage.gaussian_filter(base, 2))
shallow = np.array([0.70, 0.82, 0.87]); deep = np.array([0.36, 0.55, 0.69])
sea = shallow * (1 - depth[..., None] ** 0.6) + deep * depth[..., None] ** 0.6
paper = np.array([0.86, 0.83, 0.75])
outer = paper * 0.9 + np.zeros_like(lum)[..., None]
img = sea * (1 - landf[..., None]) + outer * landf[..., None]
# costa: linea scura sottile sul lato mare
coast = (landf > 0.5)
edge = ndimage.binary_dilation(coast) & ~coast
img[edge] = img[edge] * 0.55 + np.array([0.18, 0.26, 0.33]) * 0.45
# confini del territorio di gioco con le terre esterne non servono: TripleA ridipinge i territori
out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
out.save(MAP + "smallMap.jpeg", quality=96, subsampling=0)
import os
for old in ("smallMap.png", "smallMap.jpg"):
    if os.path.exists(MAP + old): os.remove(MAP + old)
# anteprima con i territori colorati come in gioco
import sys; sys.path.insert(0, "/home/claude"); from units import NATIONS
lay = json.load(open(B + "layout.json"))
from PIL import ImageDraw
pv = out.convert("RGB").copy(); d = ImageDraw.Draw(pv); k = SW / W
IMP = {"Bosnia", "Herzegovina-Dalmatia", "Banat"}
for n, ps in lay["polys"].items():
    if n in g["SEA"]: continue
    col = (163, 158, 142) if n in IMP else NATIONS.get(lay["owner"].get(n), (181, 174, 152))
    for p in ps: d.polygon([(x * k, y * k) for x, y in p], fill=col)
d.rectangle([60, 80, 140, 150], outline=(255, 255, 255))
pv.resize((SW * 2, SH * 2), Image.NEAREST).save(B + "minimap_preview.png")
print(SW, SH)
