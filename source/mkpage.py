import re,os,json,hashlib
h=open('page.html',encoding='utf8').read();d=open('data.json',encoding='utf8').read().replace('</','<\\/')
n=re.sub(r'<meta name="claude:search"[^>]*>','<meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer">\n<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon-180.png"><meta name="apple-mobile-web-app-title" content="德奧手帳">',h)
assert n!=h
# 網站版的地圖程式放在自己這裡，離線才讀得到
C='https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/';assert n.count(C)==2;n=n.replace(C,'base/')
open('../index.html','w',encoding='utf8',newline='\n').write(n.replace('/*DATA*/null',d));print('index.html OK')
# 離線版清單：檔名 → [內容指紋, 大小]，內容有變手機才重新下載
F=['index.html','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png']+[f'{k}/{f}' for k in('base','ph','big') for f in sorted(os.listdir('../'+k))]
L={f:[hashlib.sha256(b).hexdigest()[:16],len(b)] for f in F for b in [open('../'+f,'rb').read()]}
json.dump(L,open('../files.json','w'),separators=(',',':'));print('files.json',len(L),round(sum(v[1] for v in L.values())/1e6,1),'MB')
