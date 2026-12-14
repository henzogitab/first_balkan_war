# Builds the illustrated game notes (games/first_balkan_war.notes.html) from the game XML.
# TripleA shows this page in the game chooser and under Help > Game Notes.
# Images live in map/doc/images and are referenced by bare file name.
import os, re, shutil, sys, html
import xml.etree.ElementTree as ET
from PIL import Image

MAP = "/home/claude/dist/first_balkan_war/map/"
XML = MAP + "games/first_balkan_war.xml"
IMG = MAP + "doc/images/"
os.makedirs(IMG, exist_ok=True)
sys.path.insert(0, "/home/claude")
from units import NATIONS

root = ET.parse(XML).getroot()
players = [p.get("name") for p in root.iter("player")]
alliance = {a.get("player"): a.get("alliance") for a in root.iter("alliance")}
pus = {r.get("player"): int(r.get("quantity")) for r in root.iter("resourceGiven")}
owner = {t.get("territory"): t.get("owner") for t in root.iter("territoryOwner")}
order = []
for s in root.iter("step"):
    p = s.get("player")
    if p and p not in order: order.append(p)

tattach, uattach = {}, {}
for a in root.iter("attachment"):
    opts = {o.get("name"): o.get("value") for o in a.iter("option")}
    if a.get("name") == "territoryAttachment": tattach[a.get("attachTo")] = opts
    if a.get("name") == "unitAttachment": uattach[a.get("attachTo")] = opts
cost = {}
for r in root.iter("productionRule"):
    res = r.find("result"); c = r.find("cost")
    cost[res.get("resourceOrUnit")] = int(c.get("quantity"))
frontier_units = {}
for f in root.iter("productionFrontier"):
    frontier_units[f.get("name")] = [x.get("name")[4:] for x in f.iter("frontierRules")]
pfront = {p.get("player"): p.get("frontier") for p in root.iter("playerProduction")}

capital = {v["capital"]: t for t, v in tattach.items() if "capital" in v}
vcs = [t for t, v in tattach.items() if "victoryCity" in v]
factories = {}
for u in root.iter("unitPlacement"):
    if u.get("unitType").startswith("factory_"):
        factories.setdefault(u.get("owner"), []).append((u.get("territory"), int(u.get("unitType")[-1])))
start_units = {}
for u in root.iter("unitPlacement"):
    if not u.get("unitType").startswith("factory_") and u.get("unitType") != "fortress":
        start_units[u.get("owner")] = start_units.get(u.get("owner"), 0) + int(u.get("quantity"))

# ---------- images ----------
Image.open("/home/claude/build/preview_small.jpg").convert("RGB").resize((560, 579), Image.LANCZOS).save(IMG + "fbw_overview.jpg", quality=90)
for p in players:
    shutil.copy(MAP + f"flags/{p}.png", IMG + f"fbw_flag_{p}.png")
for u in uattach:
    who = "Ottomans"
    Image.open(MAP + f"units/{who}/{u}.png").save(IMG + f"fbw_unit_{u}.png")
for p in ("Bulgaria", "Greece", "Serbia"):
    for u in ("infantry", "battleship", "train"):
        shutil.copy(MAP + f"units/{p}/{u}.png", IMG + f"fbw_unit_{p}_{u}.png")

def hexc(c): return "#%02X%02X%02X" % c
def flag(p): return f'<img src="fbw_flag_{p}.png" width="32" height="22">'
def uimg(u): return f'<img src="fbw_unit_{u}.png" width="40" height="40">'
E = html.escape

# ---------- content ----------
DISPLAY = {"infantry": "Infantry", "redif": "Redif (reserve)", "artillery": "Artillery", "cavalry": "Cavalry",
           "machine_gun": "Machine gun", "train": "Train", "armoured_train": "Armoured train", "fortress": "Fortress",
           "battleship": "Battleship", "cruiser": "Cruiser", "torpedo_boat": "Torpedo boat", "transport": "Transport"}
UNOTE = {
 "infantry": "Backbone of every army. +1 attack when paired with an artillery unit.",
 "redif": "Cheap reserve infantry. Fills garrisons and absorbs losses.",
 "artillery": "Supports one infantry in attack (+1).",
 "cavalry": "Fast (moves 2). Good for exploiting gaps and taking empty territories.",
 "machine_gun": "Defensive specialist. Holds a line cheaply.",
 "train": "Moves 2 infantry or 1 artillery up to 3 territories, only along railways and only in non-combat move. Cannot attack. Captured if the enemy takes its territory.",
 "armoured_train": "Like the train, but defends at 3.",
 "fortress": "Static, 2 hits. Placed at the start, cannot be bought.",
 "battleship": "2 hits. Can bombard during amphibious assaults.",
 "cruiser": "Can bombard during amphibious assaults.",
 "torpedo_boat": "Cheap, fast warship to escort transports and screen the battle line.",
 "transport": "Carries 2 land units by sea. Defenceless.",
}
WHO = {
 "infantry": "All", "redif": "Ottomans, Romania", "artillery": "All", "cavalry": "All", "machine_gun": "All",
 "train": "All", "armoured_train": "Ottomans", "fortress": "Ottomans (fixed)", "battleship": "All",
 "cruiser": "All", "torpedo_boat": "All", "transport": "All",
}
SIDE_TEXT = {
 "Bulgaria": "The strongest army of the League, massed on the Thracian border. Its goal is Adrianople and the road to Constantinople, but it must keep a guard on the Danube, or Romania will strike.",
 "Serbia": "A large army ready to strike south along the Morava and Vardar valleys towards Kumanovo and Skopje. The Austrian border on its flank is closed.",
 "Montenegro": "Tiny but eager. Its only real target is the fortress of Scutari.",
 "Greece": "The only navy of the League. Controls the Aegean, cuts Ottoman reinforcements to Macedonia and marches on Salonika and Janina.",
 "Ottomans": "A large, rich empire with a weak and scattered army. Strong fortresses, interior railways and the factories of Anatolia must buy time until its economy turns the war around.",
 "Romania": "A faction of its own, not a true Ottoman ally. Neutral at the start, it covets Silistra and Southern Dobruja. It enters the war against the League at the start of round 5 (June 1913, when it really attacked Bulgaria), or earlier if Bulgaria leaves the Danube unguarded. From then on it fights on the Ottoman side and its cities count towards Ottoman victory.",
 "Italy": "Not a player. Italy holds Rhodes and keeps a strong fleet in the Sea of Rhodes. It never moves, but defends against anyone, blocking the southern sea route from Anatolia.",
}

league = [p for p in players if alliance[p] == alliance["Bulgaria"]]
otto = ["Ottomans"]
sum_l = sum(pus[p] for p in league); sum_o = sum(pus[p] for p in otto)

H = []
w = H.append
w('<table width="100%" cellpadding="6" cellspacing="0"><tr><td bgcolor="#4A2E1E">'
  '<font color="#F4EBD3" size="6"><b>First Balkan War</b></font><br>'
  '<font color="#E8D9B5"><i>October 1912 &ndash; May 1913 &middot; 7 powers &middot; 62 territories &middot; 12 sea zones</i></font>'
  '</td></tr></table>')
w('<p><b>Four small kingdoms against an empire.</b> In October 1912 Bulgaria, Serbia, Greece and Montenegro, '
  'bound together as the <b>Balkan League</b>, declared war on the Ottoman Empire to drive it out of Europe. '
  'The League had the better armies, already deployed on the frontiers. The Empire had the larger economy, '
  'strong fortresses and railways, but its troops were worn out by the war with Italy and scattered from Thrace to Albania.</p>')
w('<p>Each round covers about <b>two months</b>. Rounds 1&ndash;4 follow the real war, from October 1912 to the Treaty of London in May 1913. '
  'Romania watches from behind the Danube, and from round 5 the scenario becomes a <i>what if</i>: '
  'what if the war had gone on into the summer of 1913, when Romania did attack Bulgaria? '
  'Italy guards Rhodes as an armed neutral, and Austria-Hungary closes the north-west. '
  'The League must win fast, before Ottoman money and reinforcements change the war.</p>')
w('<p align="center"><img src="fbw_overview.jpg" width="560" height="579"><br>'
  '<font size="2"><i>Starting position</i></font></p>')

w('<h2>The sides</h2>')
w('<table border="1" cellpadding="4" cellspacing="0" width="100%">'
  '<tr bgcolor="#E8DFC8"><th></th><th>Power</th><th>Starting PUs</th><th>Capital</th><th>Factories (units per turn)</th><th>Starting units</th></tr>')
for group, name, tot in ((league, alliance["Bulgaria"], sum_l), (otto, alliance["Ottomans"], sum_o)):
    w(f'<tr bgcolor="#F4EBD3"><td colspan="6"><b>{E(name)}</b> &mdash; {tot} PUs</td></tr>')
    for p in group:
        fac = ", ".join(f"{E(t)} ({n})" for t, n in factories.get(p, [])) or "&ndash;"
        w(f'<tr><td>{flag(p)}</td><td><font color="{hexc(NATIONS[p])}"><b>{E(p)}</b></font></td>'
          f'<td align="center">{pus[p]}</td><td>{E(capital.get(p, "-"))}</td><td>{fac}</td>'
          f'<td align="center">{start_units.get(p, 0)}</td></tr>')
fac = ", ".join(f"{E(t)} ({n})" for t, n in factories.get("Romania", []))
w(f'<tr bgcolor="#F4EBD3"><td colspan="6"><b>Romania</b> &mdash; neutral at the start</td></tr>')
w(f'<tr><td>{flag("Romania")}</td><td><font color="{hexc(NATIONS["Romania"])}"><b>Romania</b></font></td>'
  f'<td align="center">0 (10 once at war)</td><td>{E(capital.get("Romania", "-"))}</td><td>{fac}</td>'
  f'<td align="center">{start_units.get("Romania", 0)}</td></tr>')
w('</table>')
for p in league + otto + ["Romania", "Italy"]:
    w(f'<p>{flag(p)} <b>{E(p)}</b> &mdash; {E(SIDE_TEXT[p])}</p>')

w('<h2>Turn order</h2>')
w('<p>' + ' &rarr; '.join(f'{flag(p)} {E(p)}' for p in order) + '</p>')
w('<p>The whole League moves first, seizing the initiative as in October 1912. The Ottomans answer with their full weight, '
  'then Romania closes the round: once at war, it strikes a Bulgaria that has just sent its troops south.</p>')
w('<h2>Romania and the calendar</h2>')
w('<table border="1" cellpadding="4" cellspacing="0"><tr bgcolor="#E8DFC8"><th>Round</th><th>Period</th><th>Historical events</th></tr>'
  '<tr><td align="center">1</td><td>Oct&ndash;Nov 1912</td><td>Kirk Kilisse, Lule Burgas, Kumanovo, fall of Salonika</td></tr>'
  '<tr><td align="center">2</td><td>Dec 1912&ndash;Jan 1913</td><td>Armistice; sieges of Adrianople, Scutari and Janina</td></tr>'
  '<tr><td align="center">3</td><td>Feb&ndash;Mar 1913</td><td>War resumes; Janina and Adrianople fall</td></tr>'
  '<tr><td align="center">4</td><td>Apr&ndash;May 1913</td><td>Scutari surrenders; Treaty of London</td></tr>'
  '<tr bgcolor="#F4EBD3"><td align="center"><b>5</b></td><td><b>Jun&ndash;Jul 1913</b></td><td><b>Romania attacks Bulgaria</b></td></tr></table>')
w('<p>Romania is <b>neutral</b> at the start: its territories cannot be entered and it collects no money. '
  'It declares war on the Balkan League and allies with the Ottomans:</p><ul>'
  '<li>at the <b>start of round 5</b>, or</li>'
  '<li>earlier, at the end of any Bulgarian turn in which <b>Vidin, Ruse or Silistra holds fewer than 2 Bulgarian land units</b> '
  '(infantry, artillery, cavalry or machine guns; trains do not count).</li></ul>'
  '<p>Bulgaria starts with exactly 2 units in each of the three Danube crossings. Moving even one of them south is a gamble. '
  'Once at war, Romania collects 10 PUs per turn and its army is already on the river.</p>')

w('<h2>Victory</h2>')
w('<p>There is <b>no turn limit</b>. At the end of each round:</p><ul>'
  '<li>the side that controls <b>9 of the 12 victory cities</b> wins;</li>'
  '<li>the <b>Balkan League wins immediately</b> if it holds <b>Constantinople</b>.</li></ul>')
w('<table border="1" cellpadding="4" cellspacing="0"><tr bgcolor="#E8DFC8"><th>Victory city</th><th>Held at start by</th></tr>')
for t in vcs:
    o = owner[t]
    w(f'<tr><td>{E(t)}</td><td>{flag(o)} {E(o)}</td></tr>')
w('</table>')
w(f'<p>At the start the Ottomans hold {sum(1 for t in vcs if owner[t] == "Ottomans")}, '
  f'the League {sum(1 for t in vcs if alliance.get(owner[t]) == alliance["Bulgaria"])}, Romania holds Bucharest and Italy holds Rhodes. '
  'Bucharest counts for the Ottomans only once Romania is at war. '
  'Rhodes counts for whoever takes it: a costly shortcut instead of a hard siege.</p>')

w('<h2>Units</h2>')
w('<table border="1" cellpadding="3" cellspacing="0" width="100%"><tr bgcolor="#E8DFC8">'
  '<th></th><th>Unit</th><th>Att</th><th>Def</th><th>Move</th><th>Cost</th><th>Who</th><th>Notes</th></tr>')
for u in DISPLAY:
    a = uattach[u]
    c = cost.get(u)
    w(f'<tr><td>{uimg(u)}</td><td><b>{DISPLAY[u]}</b></td><td align="center">{a.get("attack","0")}</td>'
      f'<td align="center">{a.get("defense","0")}</td><td align="center">{a.get("movement","0")}</td>'
      f'<td align="center">{c if c is not None else "&ndash;"}</td><td>{WHO[u]}</td><td><font size="2">{E(UNOTE[u])}</font></td></tr>')
w('</table>')
w('<p><b>Factories</b> come in four sizes. The number on the icon is how many units can be placed there each turn, '
  'regardless of cost: with little capacity, the money goes into expensive units such as ships. '
  'Factories are captured, not destroyed: a conquered Salonika becomes a base for the conqueror.</p>')
w('<p>Icons are drawn in each power\'s colour. For example: '
  + " ".join(f'<img src="fbw_unit_{p}_{u}.png" width="32" height="32">' for p in ("Bulgaria", "Serbia", "Greece") for u in ("infantry", "train", "battleship"))
  + '</p>')

w('<h2>Map and special rules</h2><ul>'
  '<li><b>Railways.</b> Territories with a railway are marked by the dashed lines between cities. '
  'Trains can only stop in, and pass through, railway territories held by you or your allies. '
  'Main lines: Constantinople&ndash;Adrianople&ndash;Plovdiv&ndash;Sofia&ndash;Nis&ndash;Belgrade, '
  'Salonika&ndash;Skopje&ndash;Nis along the Vardar, Salonika&ndash;Monastir, and Salonika&ndash;Dedeagach&ndash;Adrianople. '
  'Albania, Epirus, Montenegro and the Sanjak have none.</li>'
  '<li><b>The Danube.</b> It can only be crossed at four points, marked by circles on the river: '
  'Vidin&ndash;Craiova, Ruse&ndash;Bucharest, Silistra&ndash;Dobruja and Varna&ndash;Constanta.</li>'
  '<li><b>The Straits.</b> Constantinople is reached by land only through Chatalja, and by sea from the Black Sea '
  'or by forcing the Dardanelles and the Sea of Marmara. Constantinople and Bursa are linked across the Bosphorus.</li>'
  '<li><b>Rhodes and the Italian fleet.</b> Aydin and Adalia reach the sea only through the Sea of Rhodes. '
  'Ottoman troops raised in southern Anatolia must either march overland to Bursa or fight the Italian fleet. '
  'Italy never rebuilds: once its fleet is sunk the route stays open.</li>'
  '<li><b>Austria-Hungary</b> (Bosnia, Herzegovina-Dalmatia, Banat) is impassable.</li>'
  '<li><b>Fortresses</b> guard Constantinople, Chatalja, Adrianople, Gallipoli, Janina and Scutari.</li>'
  '<li><b>Aegean islands.</b> Lemnos, Lesbos and Chios are worth 1 PU each and are lightly held: easy targets for the Greek navy.</li>'
  '</ul>')

w('<h2>Strategy notes</h2>')
w('<p><b>Balkan League.</b> Every round of delay favours the Ottomans: their income is larger and their losses '
  'at first are mostly 0-PU border territories. Coordinate the four fronts so that the Ottomans cannot shift troops '
  'by rail from one to another. Salonika is the key: it is the hub of three railways and a factory. '
  'Greece must keep the Aegean, or Anatolian reinforcements will reach Macedonia. '
  'Bulgaria must weigh every unit it takes off the Danube: an early Romanian entry can be worth it only if Adrianople falls in exchange.</p>')
w('<p><b>Ottomans.</b> Trade space for time. Hold the fortresses, use interior railways to plug gaps, '
  'and build where it matters: Constantinople and Smyrna are far from the front but safe. '
  'Every round you survive brings Romania closer: from round 5 Bulgaria fights on two fronts. Rebuilding the fleet can win back the Aegean '
  'and reopen the sea route to Salonika.</p>')

w('<hr><p><font size="2">Map data: Natural Earth (public domain), coastlines, rivers and relief. '
  '1912 borders approximated for gameplay. Version 2.0.</font></p>')

page = "\n".join(H)
open(MAP + "games/first_balkan_war.notes.html", "w", encoding="utf-8").write(page)

# keep the XML property in step (TripleA only extracts it if the .notes.html file is missing)
xs = open(XML, encoding="utf-8").read()
xs = re.sub(r'<property name="notes" value="[^"]*"', lambda m: '<property name="notes" value="' + html.escape(page, quote=True) + '"', xs, count=1)
open(XML, "w", encoding="utf-8").write(xs)
print("notes:", len(page), "chars,", len(os.listdir(IMG)), "images")
