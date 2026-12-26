import json,math,sys,os,numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw,ImageFont
from render_h import polys,C
from sheets import SH
from dem import grid,px
def F(s,b=0):
    for f in ('C:/Windows/Fonts/segoeui%s.ttf'%('b' if b else ''),'DejaVuSans%s.ttf'%('-Bold' if b else '')):
        try: return ImageFont.truetype(f,s)
        except OSError: pass
    return ImageFont.load_default(s)
# 路寬（圖上像素）：依縮放層
WD={'motorway':(5,8,13,20,30),'trunk':(5,7,11,17,26),'primary':(4,6.5,10,15,24),'secondary':(3,5.5,9,13,21),'tertiary':(0,4.5,7.5,11,18),'residential':(0,2.6,5,8,14),'unclassified':(0,2.6,5,8,14),'living_street':(0,2.6,5,8,14),'pedestrian':(0,3,5.5,9,15),'service':(0,0,2.2,4,8),'track':(0,0,1.6,2.4,4),'footway':(0,0,1.2,2,3.4),'path':(0,0,1.4,2.2,3.6),'cycleway':(0,0,1.2,2,3.4),'steps':(0,0,1.4,2.4,4)}
for k in('motorway','trunk','primary','secondary','tertiary'): WD[k+'_link']=tuple(x*.7 for x in WD[k])
MAIN={'motorway','trunk','primary','secondary'};MAIN|={k+'_link' for k in MAIN};THIN={'path','footway','cycleway','steps','track'}
order=['path','footway','cycleway','steps','track','service','unclassified','residential','living_street','pedestrian','tertiary_link','tertiary','secondary_link','primary_link','trunk_link','motorway_link','secondary','primary','trunk','motorway']
def render(n):
    s,w,no,e_,Z,dz,src=SH[n]; lv={10.9:0,12:0,13.7:1,15:2,16:3,17:4}[Z]
    x0,y0=px(no,w,0);x1,y1=px(s,e_,0);K=2;S=2**Z*K;W=round((x1-x0)*S);H=round((y1-y0)*S)
    def P(lon,lat): x,y=px(lat,lon,0); return ((x-x0)*S,(y-y0)*S)
    Q=lambda e:[P(p['lon'],p['lat']) for p in e['geometry'] if p]
    im=Image.new('RGB',(W,H),C['land']);d=ImageDraw.Draw(im);mpp=(e_-w)*111320*math.cos(math.radians(s))/W
    def fill(p,c,ol=None):
        nonlocal d
        if p.is_empty or p.geom_type!='Polygon': return
        ex=[P(*q[:2]) for q in p.exterior.coords]
        if not p.interiors: d.polygon(ex,fill=c,outline=ol); return
        xs=[q[0] for q in ex];ys=[q[1] for q in ex];a,b=max(0,int(min(xs))),max(0,int(min(ys)));c2,d2=min(W,int(max(xs))+1),min(H,int(max(ys))+1)
        if c2<=a or d2<=b: return
        m=Image.new('L',(c2-a,d2-b),0);md=ImageDraw.Draw(m);md.polygon([(x-a,y-b) for x,y in ex],fill=255)
        for r in p.interiors: md.polygon([(P(*q[:2])[0]-a,P(*q[:2])[1]-b) for q in r.coords],fill=0)
        im.paste(c,(a,b),m)
    T=[(e,e.get('tags',{})) for e in json.load(open(f'o2/{src}.json',encoding='utf8'))['elements']]
    A=lambda f,c:[fill(p,c) for e,t in T if e['type']!='node' and f(t) for p in polys(e)]
    A(lambda t:t.get('landuse')=='residential' and 'highway' not in t,C['res'])
    A(lambda t:t.get('aeroway')=='aerodrome' and lv<4,(233,232,238))
    if lv: A(lambda t:t.get('landuse') in('grass','meadow'),C['grass'])
    A(lambda t:t.get('leisure') in('park','garden'),C['park'])
    A(lambda t:t.get('landuse')=='forest' or t.get('natural')=='wood',C['forest'])
    if dz:
        G,(a,b,c,dd)=grid((s,w,no,e_),dz);g=np.asarray(Image.fromarray(G.astype('f')).resize((W,H),Image.BICUBIC,box=(a,b,c,dd))).astype(float)
        gy,gx=np.gradient(g,mpp);hs=(np.sin(np.pi/4)+np.cos(np.pi/4)*(gx+gy)*np.sin(np.pi/4))/np.sqrt(1+gx**2+gy**2)
        k=(1+(np.clip(hs/np.sin(np.pi/4),.35,1.06)-1)*(.75 if lv<3 else .5))[...,None]
        im=Image.fromarray(np.clip(np.asarray(im).astype(float)*k,0,255).astype('uint8'));d=ImageDraw.Draw(im)
    A(lambda t:t.get('natural')=='water',C['water'])
    def ln(q,c,k):
        if len(q)<2: return
        k=max(1,round(k*K));d.line(q,fill=c,width=k,joint='curve')
        if k>4:
            for z in(q[0],q[-1]): d.ellipse([z[0]-k/2,z[1]-k/2,z[0]+k/2,z[1]+k/2],fill=c)
    for e,t in T:
        if 'waterway' in t and e['type']=='way' and t.get('tunnel') is None: ln(Q(e),C['water'],(3,5,7,9,12)[lv] if t['waterway']!='stream' else (0,1,2,3,4)[lv])
    if lv>=3:
        A(lambda t:t.get('aeroway')=='apron',(226,226,230))
        for e,t in T:
            if t.get('building') or t.get('aeroway')=='terminal':
                c=C['bld2'] if t.get('building') in('church','cathedral','castle','chapel','train_station') or t.get('aeroway')=='terminal' else C['bld']
                for p in polys(e): fill(p,c,(196,184,172))
    for e,t in T:
        if t.get('aeroway') in('runway','taxiway') and e['type']=='way': ln(Q(e),(214,214,220),(45 if t['aeroway']=='runway' else 18)/mpp/K)
    R=[(t['highway'],Q(e),t) for e,t in T if t.get('highway') in WD and WD[t['highway']][lv] and e['type']=='way' and t.get('area')!='yes']
    R.sort(key=lambda r:order.index(r[0]))
    tun=lambda t:t.get('tunnel') in('yes','building_passage')
    for h,q,t in R:
        if h not in THIN and not tun(t): ln(q,C['mcase'] if h in MAIN else C['case'],WD[h][lv]+(2 if lv<2 else 3))
    for h,q,t in R:
        if h in THIN:
            if not tun(t) and 'indoor' not in t and 'level' not in t and t.get('covered')!='yes': ln(q,C['path'],WD[h][lv])
        else: ln(q,((250,240,214) if h in MAIN else (240,238,234)) if tun(t) else C['main'] if h in MAIN else C['road'],WD[h][lv])
    for e,t in T:
        if t.get('railway') and e['type']=='way' and not(tun(t) and lv>1):
            q=Q(e)
            if t['railway']=='tram': ln(q,(205,160,160),(0,0,1,2,2)[lv]) if lv>1 else None
            elif t.get('service') and lv<3: continue
            else: ln(q,C['rail'],(3,4,4,5,6)[lv]);ln(q,(245,245,245),1 if lv<3 else 2)
        if t.get('route')=='ferry' and e['type']=='way': ln(Q(e),(110,160,200),3)
    col={'novice':(60,150,80),'easy':(45,110,200),'intermediate':(214,48,49),'advanced':(30,30,34)}
    if src.endswith('_sf'):
        PS=[(Q(e),col[t['piste:difficulty']]) for e,t in T if t.get('piste:type')=='downhill' and e['type']=='way' and t.get('piste:difficulty') in col]
        k=(0,5,8,10,12)[lv]
        for q,c in PS:
            if q[0]==q[-1] and len(q)>8: o=Image.new('L',im.size,0);ImageDraw.Draw(o).polygon(q,fill=120);im.paste((255,255,255),(0,0),o);d=ImageDraw.Draw(im)
        for q,c in PS:
            if not(q[0]==q[-1] and len(q)>8): ln(q,(255,255,255),k+4);ln(q,c,k-1)
    if lv and not src.endswith('muc'):
        for e,t in T:
            if (t.get('aerialway') in('cable_car','chair_lift','gondola','t-bar','platter','drag_lift') or t.get('railway')=='funicular') and e['type']=='way':
                q=Q(e);ln(q,(70,60,90),3 if lv<2 else 4)
                for (ax,ay),(bx,by) in zip(q,q[1:]):
                    L=math.hypot(bx-ax,by-ay)
                    for j in range(int(L//(40*K))): x=ax+(bx-ax)*(j+.5)*40*K/L;y=ay+(by-ay)*(j+.5)*40*K/L;d.rectangle([x-3*K,y-3*K,x+3*K,y+3*K],fill=(70,60,90))
    im=im.resize((W//K,H//K),Image.LANCZOS);d=ImageDraw.Draw(im);W//=K;H//=K;S/=K;R=[(h,[(x/K,y/K) for x,y in q],t) for h,q,t in R]
    # 地名
    used=[]
    if lv<2:
        rk={'city':0,'town':1,'village':2,'suburb':2,'quarter':3}
        for e,t in sorted([x for x in T if x[0]['type']=='node' and x[1].get('place') in rk and 'name' in x[1]],key=lambda x:rk[x[1]['place']]+(0 if x[1].get('population') else .5)):
            r=rk[t['place']];f=F((38,30,25,22)[r],r<2);x,y=P(e['lon'],e['lat']);nm=t['name'];tw=f.getlength(nm)
            if not(tw/2+6<x<W-tw/2-6 and 24<y<H-24) or any(abs(x-u)<(tw+v)/2+14 and abs(y-z)<40 for u,z,v in used): continue
            d.text((x,y),nm,font=f,fill=(84,78,88),anchor='mm',stroke_width=4,stroke_fill=(255,255,255));used.append((x,y,tw))
    # 路名
    f=F(24);best={}
    ok=order[10:] if lv==1 else order[6:]
    for h,q,t in R:
        nm=t.get('name')
        if not nm or h not in ok or lv==0 or tun(t): continue
        for a,b in zip(q,q[1:]):
            m=((a[0]+b[0])/2,(a[1]+b[1])/2)
            if 0<m[0]<W and 0<m[1]<H: best.setdefault(nm,[]).append((math.hypot(b[0]-a[0],b[1]-a[1]),a,b,order.index(h)))
    it=[(sum(x[0] for x in ss)*(1.6 if ss[0][3]>9 else 1),nm,sorted(ss,reverse=True)) for nm,ss in best.items()]
    mx=int(W*H/(170000 if lv>2 else 120000))+len(used)
    for tot,nm,ss in sorted(it,key=lambda x:-x[0]):
        tw=f.getlength(nm)
        if tot<tw*1.1: continue
        for L,a,b,_ in ss[:6]:
            cx,cy=(a[0]+b[0])/2,(a[1]+b[1])/2
            if not(tw/2<cx<W-tw/2 and 20<cy<H-20) or any(abs(cx-u)<(tw+v)/2*.85 and abs(cy-z)<54 for u,z,v in used): continue
            ang=math.degrees(math.atan2(a[1]-b[1],b[0]-a[0]));ang=ang-180 if ang>90 else ang+180 if ang<-90 else ang
            o=Image.new('RGBA',(int(tw)+12,40),(0,0,0,0));ImageDraw.Draw(o).text((6,2),nm,font=f,fill=(92,84,78,255),stroke_width=3,stroke_fill=(255,255,255,235))
            o=o.rotate(ang,expand=True,resample=Image.BICUBIC);im.paste(o,(int(cx-o.width/2),int(cy-o.height/2)),o);used.append((cx,cy,tw));break
        if len(used)>mx: break
    im.save(f'../base/{n}.webp',quality=78,method=5);return n,im.size,os.path.getsize(f'../base/{n}.webp')//1024
if __name__=='__main__':
    N=sys.argv[1:] or list(SH)
    with ProcessPoolExecutor(5) as ex:
        for r in ex.map(render,N): print(*r,flush=True)
