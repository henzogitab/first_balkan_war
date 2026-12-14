# Generatore XML TripleA - Prima guerra balcanica (1912)
from xml.sax.saxutils import quoteattr as q

# ---------------- TERRITORI ----------------
# nome: (proprietario, PU, ferrovia, citta_vittoria, capitale)
T = {}
def t(name, owner, pu=0, rail=False, vc=False, cap=None):
    T[name] = dict(owner=owner, pu=pu, rail=rail, vc=vc, cap=cap)

O, R, B, S, M, G, I = "Ottomans", "Romania", "Bulgaria", "Serbia", "Montenegro", "Greece", "Italy"

# Tracia
t("Constantinople", O, 6, True, True, O)
t("Chatalja", O, 1, True)
t("Lule Burgas", O, 0, True)
t("Kirk Kilisse", O, 0)
t("Adrianople", O, 4, True, True)
t("Rodosto", O, 0)
t("Gallipoli", O, 1)
t("Dedeagach", O, 1, True)
t("Gumuljina", O, 0, True)
# Anatolia
t("Bursa", O, 1, True)
t("Smyrna", O, 3, True)
t("Konya", O, 2, True)
t("Aydin", O, 1, True)
t("Adalia", O, 1)
# Isole egee
t("Lemnos", O, 1); t("Lesbos", O, 1); t("Chios", O, 1)
# Macedonia
t("Salonika", O, 5, True, True)
t("Serres", O, 0, True)
t("Kavala", O, 0, True)
t("Shtip", O, 0, True)
t("Kumanovo", O, 0, True)
t("Skopje", O, 2, True, True)
t("Monastir", O, 2, True)
t("Kozani", O, 0)
# Kosovo, Sangiaccato
t("Pristina", O, 0, True)
t("Novi Pazar", O, 0)
# Albania, Epiro
t("Scutari", O, 2, False, True)
t("Durazzo", O, 1)
t("Elbasan", O, 0)
t("Valona", O, 0)
t("Korce", O, 0)
t("Janina", O, 2, False, True)
# Bulgaria
t("Sofia", B, 4, True, True, B)
t("Plovdiv", B, 2, True)
t("Stara Zagora", B, 1, True)
t("Kyustendil", B, 1)
t("Vidin", B, 1)
t("Ruse", B, 1, True)
t("Silistra", B, 1)
t("Varna", B, 1, True)
# Serbia
t("Belgrade", S, 3, True, True, S)
t("Kragujevac", S, 1, True)
t("Nis", S, 2, True)
t("Vranje", S, 1, True)
t("Negotin", S, 1)
# Montenegro
t("Cetinje", M, 1, False, True, M)
t("Podgorica", M, 1)
# Greece
t("Athens", G, 3, True, True, G)
t("Larissa", G, 1, True)
t("Arta", G, 1)
t("Patras", G, 1, True)
t("Crete", G, 1)
# Romania
t("Bucharest", R, 4, True, True, R)
t("Ploiesti", R, 2, True)
t("Craiova", R, 2, True)
t("Dobruja", R, 1, True)
t("Constanta", R, 1, True)
# Italy
t("Rhodes", I, 0, False, True)
# Austria-Ungheria (impassabili, senza proprietario)
IMPASS = ["Bosnia", "Herzegovina-Dalmatia", "Banat"]
for n in IMPASS:
    t(n, None)

SEAS = ["North Adriatic", "South Adriatic", "Ionian Sea", "South Aegean", "Central Aegean",
        "North Aegean", "Sea of Rhodes", "Eastern Mediterranean", "Dardanelles",
        "Sea of Marmara", "South Black Sea", "West Black Sea"]

# ---------------- ADIACENZE ----------------
LAND = {
 "Constantinople": ["Chatalja", "Bursa"],
 "Chatalja": ["Lule Burgas", "Rodosto"],
 "Lule Burgas": ["Rodosto", "Kirk Kilisse", "Adrianople"],
 "Kirk Kilisse": ["Adrianople", "Stara Zagora", "Varna"],
 "Adrianople": ["Rodosto", "Dedeagach", "Plovdiv", "Stara Zagora"],
 "Rodosto": ["Gallipoli", "Dedeagach"],
 "Dedeagach": ["Gumuljina"],
 "Gumuljina": ["Kavala", "Plovdiv"],
 "Kavala": ["Serres"],
 "Serres": ["Salonika", "Shtip", "Kyustendil"],
 "Salonika": ["Shtip", "Monastir", "Kozani"],
 "Shtip": ["Kumanovo", "Skopje", "Kyustendil"],
 "Kumanovo": ["Vranje", "Kyustendil", "Skopje"],
 "Skopje": ["Pristina", "Monastir"],
 "Monastir": ["Kozani", "Korce", "Elbasan"],
 "Kozani": ["Larissa", "Korce", "Janina"],
 "Pristina": ["Novi Pazar", "Vranje", "Nis", "Podgorica", "Scutari"],
 "Novi Pazar": ["Kragujevac", "Podgorica", "Bosnia"],
 "Scutari": ["Cetinje", "Podgorica", "Durazzo"],
 "Durazzo": ["Elbasan", "Valona"],
 "Elbasan": ["Korce", "Valona"],
 "Valona": ["Korce", "Janina"],
 "Korce": ["Janina"],
 "Janina": ["Larissa", "Arta"],
 "Sofia": ["Kyustendil", "Plovdiv", "Stara Zagora", "Ruse", "Vidin", "Nis"],
 "Plovdiv": ["Stara Zagora"],
 "Stara Zagora": ["Ruse", "Varna"],
 "Kyustendil": ["Vranje"],
 "Vidin": ["Ruse", "Negotin", "Craiova"],
 "Ruse": ["Varna", "Silistra", "Bucharest"],
 "Silistra": ["Varna", "Dobruja"],
 "Varna": ["Dobruja"],
 "Belgrade": ["Kragujevac", "Negotin", "Banat", "Bosnia"],
 "Kragujevac": ["Nis"],
 "Nis": ["Vranje", "Negotin"],
 "Negotin": ["Craiova"],
 "Cetinje": ["Podgorica", "Herzegovina-Dalmatia"],
 "Podgorica": ["Bosnia"],
 "Larissa": ["Arta", "Athens"],
 "Arta": ["Patras"],
 "Athens": ["Patras"],
 "Bucharest": ["Ploiesti", "Craiova", "Dobruja"],
 "Ploiesti": ["Craiova"],
 "Dobruja": ["Constanta"],
 "Bursa": ["Smyrna", "Konya"],
 "Smyrna": ["Aydin", "Konya"],
 "Aydin": ["Adalia", "Konya"],
 "Adalia": ["Konya"],
 "Bosnia": ["Herzegovina-Dalmatia", "Banat"],
}
SEA = {
 "North Adriatic": ["Cetinje", "Herzegovina-Dalmatia", "South Adriatic"],
 "South Adriatic": ["Scutari", "Durazzo", "Valona", "Ionian Sea"],
 "Ionian Sea": ["Valona", "Arta", "Patras", "South Aegean"],
 "South Aegean": ["Athens", "Crete", "Central Aegean", "Sea of Rhodes"],
 "Central Aegean": ["Athens", "Larissa", "Smyrna", "Lesbos", "Chios", "North Aegean", "Sea of Rhodes"],
 "North Aegean": ["Salonika", "Kavala", "Gumuljina", "Dedeagach", "Gallipoli", "Lemnos", "Dardanelles"],
 "Sea of Rhodes": ["Rhodes", "Aydin", "Eastern Mediterranean"],
 "Eastern Mediterranean": ["Adalia"],
 "Dardanelles": ["Gallipoli", "Bursa", "Sea of Marmara"],
 "Sea of Marmara": ["Constantinople", "Rodosto", "Gallipoli", "Bursa", "South Black Sea"],
 "South Black Sea": ["Constantinople", "Chatalja", "Kirk Kilisse", "Bursa", "West Black Sea"],
 "West Black Sea": ["Varna", "Dobruja", "Constanta"],
}
# Le adiacenze definitive vengono dalla mappa grafica (build/adjacency.json),
# filtrate: Danubio attraversabile solo nei punti previsti, Bosforo e Dardanelles collegati.
import json, os
_adj = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", "adjacency.json")
conns = set(tuple(p) for p in json.load(open(_adj)))
for a, b in conns:
    assert a in T or a in SEAS, a
    assert b in T or b in SEAS, b

# ---------------- UNITA ----------------
# nome: (A, D, M, costo, extra opzioni)
UNITS = {
 "infantry":       dict(attack=1, defense=2, movement=1, cost=3, transportCost=1, isLandTransportable="true"),
 "redif":          dict(attack=1, defense=1, movement=1, cost=2, transportCost=1, isLandTransportable="true"),
 "artillery":    dict(attack=2, defense=2, movement=1, cost=4, transportCost=2, isLandTransportable="true"),
 "cavalry":     dict(attack=2, defense=1, movement=2, cost=4, transportCost=2),
 "machine_gun": dict(attack=1, defense=3, movement=1, cost=4, transportCost=1, isLandTransportable="true"),
 "train":          dict(attack=0, defense=0, movement=3, cost=5, isLandTransport="true", transportCapacity=2,
                        canNotMoveDuringCombatMove="true", canBeCapturedOnEnteringBy="Bulgaria:Serbia:Montenegro:Greece:Ottomans:Romania"),
 "armoured_train":dict(attack=0, defense=3, movement=3, cost=8, isLandTransport="true", transportCapacity=2,
                        canNotMoveDuringCombatMove="true"),
 "fortress":       dict(attack=0, defense=3, movement=0, cost=None, hitPoints=2),
 "battleship":      dict(attack=4, defense=4, movement=2, cost=16, isSea="true", hitPoints=2, canBombard="true", bombard=4),
 "cruiser":   dict(attack=3, defense=3, movement=2, cost=10, isSea="true", canBombard="true", bombard=3),
 "torpedo_boat":   dict(attack=2, defense=1, movement=2, cost=6, isSea="true", isDestroyer="true"),
 "transport":      dict(attack=0, defense=0, movement=2, cost=6, isSea="true", transportCapacity=2),
}
FACTORIES = {f"factory_{n}": n for n in (1, 2, 3, 4)}

LEGA_BUY = ["infantry", "artillery", "cavalry", "machine_gun", "train",
            "battleship", "cruiser", "torpedo_boat", "transport"]
FRONTIERS = {
 "productionLeague": LEGA_BUY,
 "productionOttomans": LEGA_BUY + ["redif", "armoured_train"],
 "productionRomania": LEGA_BUY + ["redif"],
}
PLAYER_FRONTIER = {B: "productionLeague", S: "productionLeague", M: "productionLeague", G: "productionLeague",
                   I: "productionLeague", O: "productionOttomans", R: "productionRomania"}

# ---------------- SCHIERAMENTO ----------------
P = []  # (proprietario, territorio, unita, quantita)
def u(owner, terr, **units):
    for k, v in units.items():
        P.append((owner, terr, k, v))

# Bulgaria
u(B, "Stara Zagora", infantry=6, artillery=3, cavalry=1)
u(B, "Plovdiv", infantry=4, artillery=2, cavalry=1)
u(B, "Kyustendil", infantry=3, artillery=1)
u(B, "Sofia", infantry=2, machine_gun=1, train=1, factory_4=1)
u(B, "Ruse", infantry=2); u(B, "Silistra", infantry=2); u(B, "Vidin", infantry=2)
u(B, "Varna", infantry=1, factory_1=1)
u(B, "West Black Sea", torpedo_boat=2)
# Serbia
u(S, "Vranje", infantry=6, artillery=3, cavalry=1)
u(S, "Nis", infantry=3, artillery=1, train=1)
u(S, "Kragujevac", infantry=3, artillery=1)
u(S, "Belgrade", infantry=1, machine_gun=1, factory_3=1)
u(S, "Negotin", infantry=2)
# Montenegro
u(M, "Podgorica", infantry=3, artillery=1)
u(M, "Cetinje", infantry=1, factory_1=1)
# Greece
u(G, "Larissa", infantry=5, artillery=2, cavalry=1, train=1)
u(G, "Arta", infantry=2, artillery=1)
u(G, "Athens", infantry=1, factory_3=1)
u(G, "Crete", infantry=1)
u(G, "South Aegean", battleship=1, cruiser=1, torpedo_boat=2, transport=1)
u(G, "Ionian Sea", torpedo_boat=1)
# Ottomans - Tracia
u(O, "Constantinople", infantry=2, redif=2, fortress=1, train=1, factory_4=1)
u(O, "Chatalja", infantry=1, artillery=1, fortress=1)
u(O, "Adrianople", infantry=3, redif=2, artillery=2, fortress=1, armoured_train=1, factory_2=1)
u(O, "Kirk Kilisse", infantry=3, redif=2, artillery=1)
u(O, "Lule Burgas", infantry=2, redif=1)
u(O, "Gallipoli", infantry=1, fortress=1)
u(O, "Dedeagach", redif=1); u(O, "Rodosto", redif=1)
# Ottomans - Anatolia
u(O, "Bursa", infantry=1, redif=1)
u(O, "Smyrna", redif=2, factory_3=1)
u(O, "Konya", redif=2); u(O, "Aydin", redif=1); u(O, "Adalia", redif=1)
# Ottomans - isole
u(O, "Lemnos", redif=1); u(O, "Lesbos", redif=1); u(O, "Chios", redif=1)
# Ottomans - Macedonia, Albania
u(O, "Kumanovo", infantry=2, artillery=1, cavalry=1)
u(O, "Skopje", infantry=2, redif=1, artillery=1, train=1, factory_1=1)
u(O, "Monastir", infantry=2, redif=1, artillery=1)
u(O, "Salonika", infantry=2, redif=2, armoured_train=1, factory_2=1)
u(O, "Kozani", infantry=1, redif=1)
u(O, "Janina", infantry=1, redif=1, fortress=1)
u(O, "Scutari", infantry=1, redif=1, artillery=1, fortress=1)
for n in ("Pristina", "Novi Pazar", "Serres", "Durazzo"):
    u(O, n, redif=1)
# Ottomans - flotta
u(O, "Sea of Marmara", battleship=2, cruiser=1, torpedo_boat=2, transport=2)
u(O, "South Black Sea", torpedo_boat=1)
# Romania
u(R, "Dobruja", infantry=3, artillery=1, cavalry=1)
u(R, "Craiova", infantry=3, artillery=1)
u(R, "Bucharest", infantry=2, artillery=1, machine_gun=1, train=1, factory_3=1)
u(R, "Constanta", infantry=2, factory_1=1)
# Italy
u(I, "Rhodes", infantry=2)
u(I, "Sea of Rhodes", battleship=2, cruiser=2, torpedo_boat=1)

for owner, terr, unit, qty in P:
    assert terr in T or terr in SEAS, terr
    assert unit in UNITS or unit in FACTORIES, unit

PLAYERS = [B, S, M, G, O, R, I]
ALLIANCE = {B: "Balkan League", S: "Balkan League", M: "Balkan League", G: "Balkan League",
            O: "Ottoman Empire", R: "Romania", I: "Italy"}
TURN_ORDER = [B, S, M, G, O, R]  # l'Italy non ha turni: difende soltanto

# ---------------- SCRITTURA ----------------
L = []
w = L.append
w('<?xml version="1.0" encoding="UTF-8"?>')
w('<game>')
w('  <info name="First Balkan War" version="2.0"/>')
w('  <loader javaClass="games.strategy.triplea.TripleA"/>')
w('  <triplea minimumVersion="2.5"/>')
w('  <diceSides value="6"/>')
w('  <map>')
for n in T:
    w(f'    <territory name={q(n)}/>')
for s in SEAS:
    w(f'    <territory name={q(s)} water="true"/>')
for a, b in sorted(conns):
    w(f'    <connection t1={q(a)} t2={q(b)}/>')
w('  </map>')
w('  <resourceList>\n    <resource name="PUs"/>\n  </resourceList>')
w('  <playerList>')
for p in PLAYERS:
    w(f'    <player name={q(p)} optional="false"/>')
for p in PLAYERS:
    w(f'    <alliance player={q(p)} alliance={q(ALLIANCE[p])}/>')
w('  </playerList>')
w('  <unitList>')
for n in list(UNITS) + list(FACTORIES):
    w(f'    <unit name={q(n)}/>')
w('  </unitList>')
w('  <relationshipTypes>')
for rt in ("War", "Allied", "Neutral"):
    w(f'    <relationshipType name="{rt}"/>')
w('  </relationshipTypes>')
w('  <territoryEffectList>\n    <territoryEffect name="NoRailway"/>\n  </territoryEffectList>')

w('  <gamePlay>')
for name, cls, disp in [
    ("initDelegate", "InitializationDelegate", "Initializing Delegates"),
    ("battle", "BattleDelegate", "Combat"),
    ("move", "MoveDelegate", "Combat Move"),
    ("place", "PlaceDelegate", "Place Units"),
    ("purchase", "PurchaseDelegate", "Purchase Units"),
    ("endTurn", "EndTurnDelegate", "Turn Complete"),
    ("endRound", "EndRoundDelegate", "Round Complete")]:
    w(f'    <delegate name="{name}" javaClass="games.strategy.triplea.delegate.{cls}" display="{disp}"/>')
w('    <sequence>')
w('      <step name="gameInitDelegate" delegate="initDelegate" maxRunCount="1"/>')
for p in TURN_ORDER:
    k = p.lower()
    w(f'      <step name="{k}Purchase" delegate="purchase" player="{p}"/>')
    w(f'      <step name="{k}CombatMove" delegate="move" player="{p}"/>')
    w(f'      <step name="{k}Battle" delegate="battle" player="{p}"/>')
    w(f'      <step name="{k}NonCombatMove" delegate="move" player="{p}" display="Non Combat Move"/>')
    w(f'      <step name="{k}Place" delegate="place" player="{p}"/>')
    w(f'      <step name="{k}EndTurn" delegate="endTurn" player="{p}"/>')
w('      <step name="endRoundStep" delegate="endRound"/>')
w('    </sequence>')
w('  </gamePlay>')

w('  <production>')
for n, d in UNITS.items():
    if d["cost"] is None:
        continue
    w(f'    <productionRule name="buy_{n}">')
    w(f'      <cost resource="PUs" quantity="{d["cost"]}"/>')
    w(f'      <result resourceOrUnit="{n}" quantity="1"/>')
    w('    </productionRule>')
for fr, items in FRONTIERS.items():
    w(f'    <productionFrontier name="{fr}">')
    for n in items:
        w(f'      <frontierRules name="buy_{n}"/>')
    w('    </productionFrontier>')
for p in PLAYERS:
    w(f'    <playerProduction player={q(p)} frontier="{PLAYER_FRONTIER[p]}"/>')
w('  </production>')

w('  <attachmentList>')
def att(name, to, cls, typ, opts):
    w(f'    <attachment name="{name}" attachTo={q(to)} javaClass="games.strategy.triplea.attachments.{cls}" type="{typ}">')
    for o in opts:
        if len(o) == 3:
            w(f'      <option name="{o[0]}" value={q(str(o[1]))} count="{o[2]}"/>')
        else:
            w(f'      <option name="{o[0]}" value={q(str(o[1]))}/>')
    w('    </attachment>')

for n, d in UNITS.items():
    opts = [(k, v) for k, v in d.items() if k != "cost"]
    att("unitAttachment", n, "UnitAttachment", "unitType", opts)
for n, cap in FACTORIES.items():
    att("unitAttachment", n, "UnitAttachment", "unitType", [
        ("canProduceUnits", "true"), ("canProduceXUnits", cap), ("isInfrastructure", "true"),
        ("movement", 0), ("attack", 0), ("defense", 0),
        ("canBeCapturedOnEnteringBy", "Bulgaria:Serbia:Montenegro:Greece:Ottomans:Romania")])

att("supportAttachmentArtillery", "artillery", "UnitSupportAttachment", "unitType", [
    ("unitType", "infantry"), ("faction", "allied"), ("side", "offence"), ("dice", "strength"),
    ("bonus", 1), ("number", 1), ("bonusType", "ArtyOld"),
    ("players", "Bulgaria:Serbia:Montenegro:Greece:Ottomans:Romania:Italy")])

att("territoryEffectAttachment", "NoRailway", "TerritoryEffectAttachment", "territoryEffect",
    [("unitsNotAllowed", "train:armoured_train")])

for n, d in T.items():
    opts = []
    if n in IMPASS:
        opts.append(("isImpassable", "true"))
    else:
        opts.append(("production", d["pu"]))
        if d["cap"]:
            opts.append(("capital", d["cap"]))
        if d["vc"]:
            opts.append(("victoryCity", 1))
        if not d["rail"]:
            opts.append(("territoryEffect", "NoRailway"))
    att("territoryAttachment", n, "TerritoryAttachment", "territory", opts)

for rt, arche in (("War", "war"), ("Allied", "allied"), ("Neutral", "neutral")):
    att("relationshipTypeAttachment", rt, "RelationshipTypeAttachment", "relationship", [("archeType", arche)])

# ---------- ROMANIA: neutrale fino al round 5, o prima se il Danubio resta sguarnito ----------
LEAGUE = [B, S, M, G]
romania_war = [("relationshipChange", f"{R}:{p}:any:War") for p in LEAGUE] + [("relationshipChange", f"{R}:{O}:any:Allied")]
att("conditionAttachment_RomaniaNeutral", R, "RulesAttachment", "player",
    [("relationship", f"{R}:{B}:anyNeutral")])
# il nord bulgaro e' presidiato se Vidin, Ruse e Silistra hanno ciascuna almeno 2 unita' bulgare di terra
att("conditionAttachment_DanubeGuarded", B, "RulesAttachment", "player", [
    ("directPresenceTerritories", "Vidin:Ruse:Silistra", 3),
    ("unitPresence", "infantry:redif:artillery:cavalry:machine_gun", 2)])
att("conditionAttachment_DanubeUnguarded", B, "RulesAttachment", "player", [
    ("conditions", "conditionAttachment_DanubeGuarded"), ("invert", "true")])
att("conditionAttachment_Round5", R, "RulesAttachment", "player", [("rounds", "5-+")])
att("triggerAttachment_RomaniaEntersUnguarded", R, "TriggerAttachment", "player",
    [("conditions", "conditionAttachment_DanubeUnguarded:conditionAttachment_RomaniaNeutral"),
     ("when", "after:bulgariaEndTurn")] + romania_war +
    [("notification", "RomaniaUnguarded"), ("players", ":".join([B, S, M, G, O, R])), ("uses", 1)])
att("triggerAttachment_RomaniaEntersRound5", R, "TriggerAttachment", "player",
    [("conditions", "conditionAttachment_Round5:conditionAttachment_RomaniaNeutral"),
     ("when", "before:bulgariaPurchase")] + romania_war +
    [("notification", "RomaniaRound5"), ("players", ":".join([B, S, M, G, O, R])), ("uses", 1)])
# finche' e' neutrale la Romania non accumula denaro
att("triggerAttachment_RomaniaNoFundsWhileNeutral", R, "TriggerAttachment", "player", [
    ("conditions", "conditionAttachment_RomaniaNeutral"), ("when", "before:romaniaPurchase"),
    ("resource", "PUs"), ("resourceCount", -999), ("players", R)])

VC = [n for n, d in T.items() if d["vc"]]
vclist = ":".join(VC)
att("conditionAttachment_League9Cities", B, "RulesAttachment", "player",
    [("alliedOwnershipTerritories", vclist, 9)])
att("conditionAttachment_LeagueConstantinople", B, "RulesAttachment", "player",
    [("alliedOwnershipTerritories", "Constantinople", 1)])
att("conditionAttachment_Ottomans9Cities", O, "RulesAttachment", "player",
    [("alliedOwnershipTerritories", vclist, 9)])
att("triggerAttachment_LeagueVictory", B, "TriggerAttachment", "player", [
    ("conditions", "conditionAttachment_League9Cities:conditionAttachment_LeagueConstantinople"),
    ("conditionType", "OR"), ("when", "after:romaniaEndTurn"),
    ("players", "Bulgaria:Serbia:Montenegro:Greece"),
    ("victory", "The Balkan League has won the war!")])
att("triggerAttachment_OttomanVictory", O, "TriggerAttachment", "player", [
    ("conditions", "conditionAttachment_Ottomans9Cities"), ("when", "after:romaniaEndTurn"),
    ("players", "Ottomans"),
    ("victory", "The Ottoman Empire has repelled the Balkan League!")])
w('  </attachmentList>')

w('  <initialize>')
w('    <ownerInitialize>')
for n, d in T.items():
    if d["owner"]:
        w(f'      <territoryOwner territory={q(n)} owner={q(d["owner"])}/>')
w('    </ownerInitialize>')
w('    <unitInitialize>')
for owner, terr, unit, qty in P:
    w(f'      <unitPlacement unitType="{unit}" territory={q(terr)} quantity="{qty}" owner={q(owner)}/>')
w('    </unitInitialize>')
w('    <resourceInitialize>')
income = {p: 0 for p in PLAYERS}
for d in T.values():
    if d["owner"]:
        income[d["owner"]] += d["pu"]
income[R] = 0  # la Romania parte senza denaro: incassa solo dopo l'entrata in guerra
for p in PLAYERS:
    w(f'      <resourceGiven player={q(p)} resource="PUs" quantity="{income[p]}"/>')
w('    </resourceInitialize>')
w('    <relationshipInitialize>')
for p in (B, S, M, G, O):
    w(f'      <relationship type="Neutral" player1={q(R)} player2={q(p)} roundValue="1"/>')
w('    </relationshipInitialize>')
w('  </initialize>')

w('  <propertyList>')
for name, val in [("mapName", "first_balkan_war")]:
    w(f'    <property name="{name}" value="{val}" editable="false"><string/></property>')
for name, val in [("Use Triggers", "true"), ("Capture Units On Entering Territory", "true"),
                  ("Neutrals Are Impassable", "true"), ("Units Repair Hits End Turn", "true"),
                  ("Use Destroyers and Artillery", "true")]:
    w(f'    <property name="{name}" value="{val}" editable="false"><boolean/></property>')
w('    <property name="notes" value=' + q('<h2>First Balkan War (1912&ndash;1913)</h2><p>October 1912: Bulgaria, Serbia, Greece and Montenegro form the Balkan League and attack the Ottoman Empire. In this scenario Romania fights on the Ottoman side from the start.</p><h3>Sides</h3><ul><li><b>Balkan League</b>: Bulgaria, Serbia, Montenegro, Greece. Better armies on the border, lower income.</li><li><b>Ottoman Empire and Romania</b>: weaker, scattered armies, but a larger economy.</li><li><b>Italy</b> does not take turns. It only defends Rhodes and its fleet in the Sea of Rhodes, and is at war with everyone.</li></ul><p>Austria-Hungary (Bosnia, Herzegovina-Dalmatia, Banat) is impassable. The Danube can only be crossed at Vidin, Ruse, Silistra and Varna.</p><h3>Victory</h3><p>A side wins by controlling 9 of the 12 victory cities at the end of a round. The Balkan League also wins immediately by taking Constantinople.</p><h3>Special units</h3><ul><li><b>Redif</b>: cheap Ottoman and Romanian reserve infantry (A1 D1).</li><li><b>Fortress</b>: static defence (D3, 2 hits) at Constantinople, Chatalja, Adrianople, Gallipoli, Janina and Scutari. Cannot be bought.</li><li><b>Train</b>: carries 2 infantry or 1 artillery, moves 3 but only during non-combat movement, only on railway territories you or your allies control. Captured if the enemy enters its territory.</li><li><b>Armoured train</b> (Ottomans only): like the train, but defends at 3.</li><li><b>Factories</b> 1&ndash;4: the number is how many units can be placed there each turn.</li></ul>') + ' editable="false"><string/></property>')
w('  </propertyList>')
w('</game>')

open(os.environ.get("XML_OUT", "first_balkan_war.xml"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("Starting PUs:", income)
print("Victory cities:", len(VC), VC)
print("Territories:", len(T), "Seas:", len(SEAS), "Connections:", len(conns))
