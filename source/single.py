import re,base64,io,os,sys,urllib.request
from PIL import Image
S='..';O=sys.argv[1]
h=open(S+'/index.html',encoding='utf-8').read()
def get(u):return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})).read().decode()
B='https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/'
css=re.sub(r'url\([^)]*\)','none',get(B+'leaflet.min.css'));js=get(B+'leaflet.min.js').replace('</script','<\\/script')
js=re.sub(r'//# sourceMappingURL.*','',js)
def one(p,n):
    global h
    m=re.findall(p,h);assert len(m)==1,(p,len(m));h=re.sub(p,lambda _:n,h)
one(r'\n<link rel="manifest".*','')
one(r'<link[^>]*leaflet\.min\.css[^>]*>','<style>'+css+'</style>')
h=h.replace('url(base/hand.woff2)','url(data:font/woff2;base64,'+base64.b64encode(open(S+'/base/hand.woff2','rb').read()).decode()+')');assert 'data:font/woff2' in h
d={}
for k in('base','ph','big'):
    for f in sorted(os.listdir(f'{S}/{k}')):
        if not f.endswith('.webp'):continue
        b=open(f'{S}/{k}/{f}','rb').read()
        if k=='big':
            im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((1100,1100));o=io.BytesIO();im.save(o,'WEBP',quality=74,method=6)
            if len(o.getvalue())<len(b):b=o.getvalue()
        d[f'{k}/{f}']=base64.b64encode(b).decode()
import json
boot='<script>const IMGD='+json.dumps(d,separators=(',',':'))+''';const IMGU={};
function IMG(p){if(IMGU[p])return IMGU[p];const s=IMGD[p];if(!s)return '';const b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return IMGU[p]=URL.createObjectURL(new Blob([a],{type:'image/webp'}))}</script>'''
one(r'<script[^>]*leaflet\.min\.js[^>]*></script>','<script>'+js+'</script>'+boot)
def rp(a,b):
    global h
    assert h.count(a)==1,(a,h.count(a));h=h.replace(a,b)
rp('src="ph/${k}.webp"','src="${IMG(`ph/${k}.webp`)}"')
rp('`base/${n}.webp`','IMG(`base/${n}.webp`)')
rp('src="base/region.webp"','src="${IMG(\'base/region.webp\')}"')
rp('src="big/${k}.webp"','src="${IMG(`big/${k}.webp`)}"')
rp('''onerror="this.onerror=null;this.src='ph/${k}.webp'"''','')
if not re.match(r'\s*<!doctype',h,re.I):h='<!DOCTYPE html>\n<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>'+h+'</body></html>'
open(O,'w',encoding='utf-8',newline='\n').write(h);print(len(h)/1e6,'MB',len(d))
