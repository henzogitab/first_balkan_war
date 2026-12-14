# File letti dal server delle mappe di TripleA: description.html e preview.png nella cartella principale.
from PIL import Image
ROOT = "/home/claude/dist/first_balkan_war/"
import os
os.makedirs(ROOT + "description", exist_ok=True)
_im = Image.open("/home/claude/build/preview_small.jpg").convert("RGB")
_im = _im.resize((400, round(_im.height * 400 / _im.width)), Image.LANCZOS)
_im.save(ROOT + "preview.png", optimize=True)
_im.save(ROOT + "description/TripleA_first_balkan_war_mini.png", optimize=True)
open(ROOT + "description.html", "w", encoding="utf-8").write(
"<b>October 1912 &ndash; May 1913.</b> Bulgaria, Serbia, Greece and Montenegro form the Balkan League "
"to drive the Ottoman Empire out of Europe.<br><br>"
"7 powers, 62 territories, 12 sea zones, on a relief map drawn from real geographic data.<br><br>"
"<b>Balkan League</b> (Bulgaria, Serbia, Montenegro, Greece): better armies, already on the borders.<br>"
"<b>Ottoman Empire</b>: weaker, scattered troops but a larger economy, fortresses and interior railways.<br>"
"<b>Romania</b> waits behind the Danube: it enters the war at round 5 (June 1913), or earlier if Bulgaria leaves the river unguarded.<br>"
"<b>Italy</b> holds Rhodes as an armed neutral; Austria-Hungary is impassable.<br><br>"
"Win by holding 9 of 12 victory cities at the end of a round, no turn limit. "
"The League also wins at once by taking Constantinople.<br><br>"
"Special units: Ottoman redif reserves, fortresses, trains and armoured trains that move only along railways, "
"and factories of four sizes.")
open(ROOT + "README.md", "w", encoding="utf-8").write("""# First Balkan War (TripleA map)

October 1912 – May 1913. The Balkan League (Bulgaria, Serbia, Montenegro, Greece) against the Ottoman Empire. Romania starts neutral and enters the war at round 5 (June 1913), or earlier if Bulgaria leaves the Danube unguarded.

![preview](preview.png)

- 7 powers, 62 territories, 12 sea zones
- Each round is about two months: rounds 1–4 follow the real war, round 5 onwards is a *what if*
- Victory: 9 of 12 victory cities at the end of a round, or Constantinople for the League
- Special units: redif, fortresses, trains and armoured trains (railways only), factories of four sizes

Full rules and notes are in the game itself (`map/games/first_balkan_war.notes.html`).

## Install

Copy this folder into TripleA's `downloadedMaps` folder.

## Sources

`map/source` contains the Python scripts that generate the map, tiles, units and game XML. Map data: Natural Earth (public domain).
""")
print("ok")
