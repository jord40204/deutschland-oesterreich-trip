import truststore; truststore.inject_into_ssl()
import urllib.request,urllib.parse,json,time,os,sys
from sheets import *
os.makedirs('o2',exist_ok=True)
def run(P,first):
    eps=['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter']
    eps=eps[first:]+eps[:first]
    for p in P:
        f=f'o2/{p}.json'
        if os.path.exists(f): continue
        bb=','.join(map(str,box(p))); t=p[0]
        nat='way[natural=water];relation[natural=water];way[waterway~"^(river|canal)$"];way[landuse~"^(forest|residential)$"];relation[landuse=forest];way[natural=wood];relation[natural=wood];'
        if t=='Y': q='way[highway~"^(motorway|trunk|primary)$"];way[railway=rail][!service][usage~"main|branch"];way[natural=water][name];relation[natural=water][name];way[waterway=river];node[place~"^(city|town)$"];'
        elif t=='X': q='way[highway~"^(motorway|trunk|primary|secondary)$"];way[railway~"^(rail|light_rail)$"][!service];'+nat+'way[aeroway=aerodrome];node[place~"^(city|town|village)$"];'
        elif t=='W': q='way[highway~"^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|pedestrian|living_street)$"];way[railway~"^(rail|light_rail|funicular)$"][!service];way[aerialway];way["piste:type"=downhill];way[route=ferry];way[leisure=park];relation[leisure=park];way[landuse~"^(meadow|grass)$"];'+nat+'node[place~"^(city|town|village|suburb|quarter)$"];'
        else:
            b2=','.join(map(str,bbox_b(p)))
            q='way[highway];way[railway~"^(rail|tram|funicular|light_rail)$"];way[aerialway];way["piste:type"=downhill];way[route=ferry];way[leisure~"^(park|garden)$"];relation[leisure=park];way[landuse~"^(meadow|grass)$"];way[waterway=stream];way[aeroway];way[building]('+b2+');relation[building]('+b2+');'+nat
        q=f'[out:json][timeout:180][bbox:{bb}];({q});out geom;'
        for i in range(6):
            ep=eps[i%2]
            try:
                d=urllib.request.urlopen(urllib.request.Request(ep,data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'trip-map-builder/1.0'}),timeout=240).read(); j=json.loads(d)
                assert j['elements'] and 'remark' not in j,j.get('remark'); open(f,'wb').write(d); print(p,len(d)//1024,'KB',len(j['elements']),flush=True); break
            except Exception as e: print(p,'fail',ep[8:30],str(e)[:90],flush=True); time.sleep(12)
        time.sleep(4)
A=sorted({v[6] for v in SH.values()})
import threading
T=[threading.Thread(target=run,args=(A[i::2],i)) for i in (0,1)]
[t.start() for t in T];[t.join() for t in T];print('MISSING',[p for p in A if not os.path.exists(f'o2/{p}.json')])
