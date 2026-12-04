import json
g=json.load(open('build/geo.json'))
ROM={'Bucharest','Ploiesti','Craiova','Dobruja','Constanta'}
BUL={'Sofia','Plovdiv','Stara Zagora','Kyustendil','Vidin','Ruse','Silistra','Varna'}
DANUBE_OK={('Bucharest','Ruse'),('Craiova','Vidin'),('Dobruja','Silistra'),('Constanta','Varna')}
SPECIAL={('Bursa','Constantinople'),('South Black Sea','Sea of Marmara'),('Dardanelles','Sea of Marmara'),('Dardanelles','North Aegean')}
out=set()
for a,b,c in g['adj']:
    p=tuple(sorted((a,b)))
    if c<90: continue
    if ({a,b}&ROM) and ({a,b}&BUL) and p not in DANUBE_OK: continue
    out.add(p)
out|=SPECIAL
json.dump(sorted(out),open('build/adjacency.json','w'),indent=0)
print('connections', len(out))
