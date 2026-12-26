from shapely.geometry import LineString,Polygon
from shapely.ops import polygonize,unary_union
from PIL import ImageFont
C=dict(land=(247,245,240),forest=(205,221,200),grass=(226,234,214),park=(214,230,204),water=(160,203,226),bld=(222,213,203),bld2=(199,187,175),road=(255,255,255),case=(206,200,192),main=(255,236,190),mcase=(222,190,130),path=(176,160,140),rail=(120,120,126),res=(236,232,226))
F=lambda s:ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',s)
def polys(e):
    if e['type']=='way':
        g=[(p['lon'],p['lat']) for p in e.get('geometry',[]) if p]
        return [Polygon(g)] if len(g)>3 and g[0]==g[-1] else []
    o=[];i=[]
    for m in e.get('members',[]):
        g=[(p['lon'],p['lat']) for p in m.get('geometry',[]) if p]
        if len(g)>1: (i if m.get('role')=='inner' else o).append(LineString(g))
    try:
        P=list(polygonize(unary_union(o))); I=list(polygonize(unary_union(i))) if i else []
        if not P: return []
        u=unary_union(P)
        if I: u=u.difference(unary_union(I))
        return list(u.geoms) if hasattr(u,'geoms') else [u]
    except Exception: return []
