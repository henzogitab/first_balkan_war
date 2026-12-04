import json, shutil, os, sys
sys.path.insert(0, '/home/claude')
from units import NATIONS
MAP = "/home/claude/dist/first_balkan_war/map/"
g = json.load(open('/home/claude/build/geo.json'))
hexc = lambda c: '%02X%02X%02X' % c
props = [f"map.width={g['W']}", f"map.height={g['H']}", "map.scrollWrapX=false", "map.hasRelief=true",
         "units.scale=0.8333", "units.width=48", "units.height=48", "map.showCapitolMarkers=true", "map.showSeaZoneNames=true", "smallMap.viewer.borderColor=FFFFFF", "smallMap.viewer.fillColor=FFFFFF", "smallMap.viewer.fillAlpha=0.15", "smallMap.unit.size=3",
         "color.Impassable=A39E8E", "color.Neutral=B5AE98"] + [f"color.{n}={hexc(c)}" for n, c in NATIONS.items()]
open(MAP + "map.properties", "w").write("\n".join(props) + "\n")
ROOT = MAP[:-len("map/")]
if os.path.exists(MAP + "map.yml"): os.remove(MAP + "map.yml")
open(ROOT + "map.yml", "w").write("map_name: first_balkan_war\nversion: 1\ngames:\n  - game_name: First Balkan War\n    file_name: first_balkan_war.xml\n")
shutil.copy("/home/claude/first_balkan_war.xml", MAP + "games/first_balkan_war.xml")
print("ok")
