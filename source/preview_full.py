import json, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,'/home/claude'); from units import NATIONS
B='/home/claude/build/'; MAP='/home/claude/dist/first_balkan_war/map/'
lay=json.load(open(B+'layout.json')); g=json.load(open(B+'geo.json'))
base=Image.open(B+'base_full.png').convert('RGBA'); rel=Image.open(B+'relief_full.png')
fill=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(fill)
IMP={'Bosnia','Herzegovina-Dalmatia','Banat'}
for n,ps in lay['polys'].items():
    if n in g['SEA']: continue
    o=lay['owner'].get(n)
    col=(163,158,142) if n in IMP else NATIONS.get(o,(181,174,152))
    for p in ps: d.polygon([tuple(c) for c in p],fill=col+(255,))
img=Image.alpha_composite(base,fill); img=Image.alpha_composite(img,rel)
dr=ImageDraw.Draw(img)
fb=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',17)
fs=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf',19)
for n,(x,y) in lay['namep'].items():
    sea=n in g['SEA']
    dr.text((x,y),n,font=fs if sea else fb,fill=(235,245,250) if sea else (20,15,10),anchor='mm',stroke_width=2,stroke_fill=(40,70,95) if sea else (245,240,225))
    if not sea and lay['prod'].get(n): dr.text((x,y+17),f"{lay['prod'][n]} PUs",font=fb,fill=(20,15,10),anchor='mm',stroke_width=2,stroke_fill=(245,240,225))
import xml.etree.ElementTree as ET
root=ET.parse('/home/claude/first_balkan_war.xml').getroot()
stack={}
for u in root.iter('unitPlacement'): stack.setdefault(u.get('territory'),[]).append((u.get('owner'),u.get('unitType'),int(u.get('quantity'))))
fq=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
for t,lst in stack.items():
    pts=lay['places'].get(t,[])
    for i,(o,u,q) in enumerate(lst):
        x,y=pts[i] if i<len(pts) else (pts[-1][0]+20*(i-len(pts)+1),pts[-1][1])
        ic=Image.open(MAP+f'units/{o}/{u}.png').resize((38,38),Image.LANCZOS)
        img.alpha_composite(ic,(int(x),int(y)))
        if q>1: dr.text((x+36,y+36),str(q),font=fq,fill='white',anchor='rb',stroke_width=2,stroke_fill='black')
img=img.convert('RGB')
img.resize((img.width//3,img.height//3),Image.LANCZOS).save(B+'preview_small.jpg',quality=88)
