import re,io,base64
import numpy as np
from PIL import Image,ImageFilter
h=open('page_v3.html',encoding='utf8').read()
def r(a,b,n=1):
    global h
    assert h.count(a)==n,(h.count(a),a[:90]); h=h.replace(a,b)
# crayon texture: transparent with white streaks (tileable)
rng=np.random.default_rng(4);N=220
f=np.fft.fft2(rng.standard_normal((N,N)));fy=np.fft.fftfreq(N)[:,None]*N;fx=np.fft.fftfreq(N)[None]*N
u=(fx+fy)/2**.5;v=(fx-fy)/2**.5
t=np.real(np.fft.ifft2(f*np.exp(-(u/14)**2-(v/75)**2)));t=(t-t.mean())/t.std()
al=np.clip((t-.45)*95,0,150).astype('uint8')
im=Image.merge('RGBA',[Image.new('L',(N,N),255)]*3+[Image.fromarray(al)]);o=io.BytesIO();im.save(o,'WEBP',quality=45,method=6)
TEX='data:image/webp;base64,'+base64.b64encode(o.getvalue()).decode();print('tex',len(TEX))
css=open('extra.css',encoding='utf8').read().replace('TEX',TEX);js=open('extra.js',encoding='utf8').read()
# .big 同名衝突（費用頁合計在手機被藏起來）
h=h.replace('.sm .big','.sm .bgm').replace('.big{display:none}.sm','.bgm{display:none}.sm')
r('class="big" data-big','class="bgm" data-big');r('.mb.nl .loc{display:none}','.mb.nl .loc{display:none}.bgm{display:none!important}')
h=h.replace('.sm .bgm{display:block}','').replace('.sm .bgm{display:flex','.sm .bgm{display:flex!important')
r('</style>\n</head>',css+'</style>\n</head>')
r('<header>','''<svg width="0" height="0" style="position:absolute" aria-hidden="true"><filter id="cray" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".22 .7" numOctaves="2" seed="3" result="n"/><feColorMatrix in="n" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -5 3.4" result="a"/><feComposite in="SourceGraphic" in2="a" operator="in" result="s"/><feDisplacementMap in="s" in2="n" scale="4"/></filter><filter id="rough" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".09" numOctaves="2" seed="8" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="5"/></filter></svg>
<header>''')
r('<h1>德奧冬季旅行地圖</h1>','<h1><span class="hl">德奧冬季旅行手帳</span></h1>')
r('const LL=x=>L.latLng(x);',js+'\nconst LL=x=>L.latLng(x);')
r("ck:{}};","ck:{},me:{}};")
# 照片加 Google 地圖
r('''const pho=(k,alt,at)=>`<button''','''const pho=(k,alt,at,u)=>`<div class="phw">${u?`<a class="ml" href="${u}" target="_blank" rel="noopener" aria-label="在 Google 地圖打開${E(alt)}">${ic('pin')}Google 地圖</a>`:''}<button''')
r('<span>點我放大</span></em></button>`;','<span>點我放大</span></em></button></div>`;')
r('pho(pk(k),p.z,`data-card="${k}"`)','pho(pk(k),p.z,`data-card="${k}"`,p.ll||k===\'tera\'?gm(k):\'\')')
r('''<div class="tx"><div><h2 ${pics''','''<div class="tx">${p.ll||k==='tera'?`<a class="gmb" href="${gm(k)}" target="_blank" rel="noopener">${ic('pin')}用 Google 地圖打開這裡</a>`:''}<div><h2 ${pics''')
r("${p.ll||k==='tera'?link(gm(k),'在 Google 地圖看照片和評論'):''}",'')
r('按下面的連結可以看','按上面的按鈕可以看')
# 選單
r("['places','所有景點餐廳','list'],['cost','費用','euro'],['todo','要訂的事','cal'],['help','怎麼看','help']","['prep','行前須知','info'],['sos','緊急求助','warn'],['todo','清單','cal'],['cost','費用換錢','euro'],['picks','我們的選擇','ok'],['places','景點餐廳','list'],['help','怎麼看','help']")
r('({places:placesHtml,','({prep:prepHtml,sos:sosHtml,picks:picksHtml,places:placesHtml,')
r('return `<h2>還沒訂、還沒確認的事</h2><p>做完就打勾，這台裝置會記住。</p>','return `<section class="nt n0" style="margin-top:0"><h2>${doo(\'pass\')}<span class="hl">還沒訂、還沒確認的事</span></h2><p>做完就打勾，這台裝置會記住。</p>')
i=h.index(' <section><h2>要帶的東西</h2>');j=h.index('</section>`}',i);h=h[:i]+'</section>${packHtml()}`}'+h[j+len('</section>`}'):]
r("if(t.x)return dlg","if(t.to)return document.getElementById('p-'+t.to).scrollIntoView({behavior:still()?'auto':'smooth'});if(t.x)return dlg")
r("S.ck[k]=e.target.checked;save()}","S.ck[k]=e.target.checked;save();const n=$('#pkn');if(n)n.textContent=PACK.reduce((a,p,i)=>a+p[2].filter((_,j)=>S.ck[`k${i}-${j}`]).length,0)}const m=e.target.dataset?.me;if(m){(S.me??={})[m]=e.target.value;save()}")
# 費用
a=h.index(' return `<h2>兩個人要準備多少錢</h2>');b=h.index(' ${Object.entries(g).map(([k,t])=>`<section>',a)
h=h[:a]+''' const food=sum(x=>x.g==='吃'),tip=Math.round(food*.07/5)*5,X=[['餐廳小費','約 7%',tip],['廁所、小攤、零食','估計',30],['Seefeld 住宿稅','每人每晚 €5，3 晚。先問飯店有沒有含',30],['預備金','錯過車改搭計程車、天氣改行程',150]],xs=X.reduce((a,x)=>a+x[2],0),T=all+xs,B=[...Object.entries(g).map(([k,t])=>[t,sum(x=>x.g===k)]),['小費、雜支',tip+60],['預備金',150]],mx1=Math.max(...B.map(x=>x[1])),BC=['var(--u)','var(--p)','var(--y)','var(--g)','var(--o)','var(--line)'];
 return `<section class="nt n0" style="margin-top:0"><h2>${doo('gift')}<span class="hl">兩個人總共要花多少</span></h2><p>餐廳和天氣選項一改，這裡會跟著變。不含機票、住宿、已買的雪票和雪具。台幣用 1 歐元 37 元粗算。</p><div class="big3"><div><span>合計</span><b>${eu(Math.round(T))}</b><span>${nt(T)}</span></div><div><span>已經付了</span><b>${eu(pd)}</b><span>四段火車</span></div><div><span>還要準備</span><b>${eu(Math.round(T-pd))}</b><span>${nt(T-pd)}</span></div></div><div class="bars">${B.map(([t,v],i)=>`<div class="ba2"><span>${t}</span><i style="width:${v/mx1*100}%;--bc:${BC[i]}"></i><b>${eu(Math.round(v))}</b></div>`).join('')}</div></section>${moneyHtml(r)}
'''+h[b:]
r(" <section><h2>伴手禮買什麼、在哪買</h2>",''' <section><h2>小費、雜支、預備金　<span class="pr">${eu(xs)}</span></h2><div class="tw"><table><tbody>${X.map(x=>`<tr><td><b>${x[0]}</b><br><span class="de">${x[1]}</span></td><td class="n">${eu(x[2])}</td></tr>`).join('')}</tbody></table></div></section>
 <section class="nt n1"><h2>${doo('gift')}<span class="hl">伴手禮買什麼、在哪買</span></h2>${tb(['什麼','哪裡買','哪天'],[['莫札特巧克力（藍銀包裝是元祖）','薩爾斯堡 Fürst','1/25'],['便宜磁鐵、小東西','薩爾斯堡大學廣場市集','1/25，週日不擺'],['岩鹽、小木屋模型','哈修塔特紀念品店','1/26'],['Manner 威化餅、奧地利超市零食','Seefeld BILLA、薩爾斯堡車站 SPAR','1/20–1/25'],['Milka、HARIBO、茶包、護手霜','慕尼黑 REWE、dm，==最便宜，最後一天補==','1/27'],['++不要買++：香腸、火腿、肉醬','帶回台灣會被罰','']])}<p><button class="pick" data-view="prep">看退稅和海關規定</button></p>''')
# 每日標題插圖
r('<div class="dh"><h2>${d.d}（${d.w}）${d.h}</h2>','<div class="dh"><h2><span class="hl">${d.d}（${d.w}）</span> ${d.h}</h2>${doo(DD[day])}')
r('return `<h2>13 天怎麼移動</h2>','return `<h2>${doo(\'train\')} <span class="hl">13 天怎麼移動</span></h2>')
r('return `<h2>所有景點、餐廳、商店</h2>','return `<h2>${doo(\'castle\')} <span class="hl">所有景點、餐廳、商店</span></h2>')
r('return `<h2>這張地圖怎麼看</h2>','return `<h2>${doo(\'pass\')} <span class="hl">這本手帳怎麼看</span></h2>')
# 移動中先關掉蠟筆濾鏡
r("map.on('move moveend zoomend',vis);","map.on('move moveend zoomend',vis);const mc=map.getContainer().classList;map.on('movestart zoomstart',()=>mc.add('mv'));map.on('moveend',()=>{if(!busy)mc.remove('mv')});")
r("busy=false;clearTimeout(st);if(map){","busy=false;clearTimeout(st);if(map){map.getContainer().classList.remove('mv');")
r('fromHash();render();\n}','fromHash();render();document.fonts?.ready.then(()=>{if(map&&!map._flyToFrame)place()});\n}')
# 快速切換時，取消上一次還沒跑完的移動
r("maxZoom:o.max||16.5};map.stop();","maxZoom:o.max||16.5};clearTimeout(ft);fl=null;map.stop();")
r("function moveTo(pts){","function moveTo(pts){clearTimeout(ft);if(fl){fl=null;map.stop()}")
r("if(map){map.remove();map=null}","bye();",2)
r("function shell(){","function bye(){clearTimeout(ft);clearTimeout(st);busy=false;fl=null;if(map){map.stop();map.remove();map=null}}\nfunction shell(){")
h=h.replace('map.stop()','map._stop()')
r('慕尼黑、新天鵝堡、Seefeld、因斯布魯克、薩爾斯堡、國王湖、哈修塔特。">','慕尼黑、新天鵝堡、Seefeld、因斯布魯克、薩爾斯堡、國王湖、哈修塔特。另有行前須知、緊急求助電話、行李清單、換匯建議。手繪旅行手帳風格。">')

# ---- 清楚的分層地圖 ----
from sheets import SH
a=h.index("const ORD=['region'");b=h.index(',ov={};',a);h=h[:a]+'const SHT='+__import__('json').dumps({'region':[46.35,10.1,49.4,14.5,9.9],**{k:list(v[:5]) for k,v in SH.items()}},separators=(',',':'))+h[b:]
a=h.index(" ORD.forEach((n,z)=>{");b=h.index(" map.on('move moveend zoomend',vis);",a)
h=h[:a]+""" map.createPane('base').style.zIndex=200;map.getPane('base').style.pointerEvents='none';map.createPane('flow').style.zIndex=410;map.getPane('flow').style.pointerEvents='none';for(const n in ov)delete ov[n];
 const lay=n=>ov[n]||(ov[n]=L.imageOverlay(`base/${n}.webp`,[[SHT[n][0],SHT[n][1]],[SHT[n][2],SHT[n][3]]],{pane:'base',alt:'',zIndex:Math.round(SHT[n][4]*10)}).on('load',e=>{e.target.ok=1;tidy()}));let now='';
 const tidy=()=>{if(now&&ov[now].ok)for(const n in ov)if(n!=='region'&&n!==now)ov[n].remove()};
 /* 只用一張：蓋得住整個畫面、而且夠清楚的那張 */
 const vis=()=>{const b=map.getBounds(),z=map.getZoom(),S=b.getSouth(),N=b.getNorth(),W=b.getWest(),E0=b.getEast(),ar=(N-S)*(E0-W);let c=[];for(const n in SHT){const a=SHT[n],h=Math.min(N,a[2])-Math.max(S,a[0]),w=Math.min(E0,a[3])-Math.max(W,a[1]);if(h>0&&w>0)c.push([n,a[4],h*w/ar])}
  const full=c.filter(x=>x[2]>.96),ok=full.filter(x=>x[1]>=z+.35).sort((x,y)=>x[1]-y[1])[0]||full.sort((x,y)=>y[1]-x[1])[0],n=ok?ok[0]:c.sort((x,y)=>y[2]-x[2])[0]?.[0]||'region';lay('region').addTo(map);if(n===now)return;now=n;map._sheet=n;lay(n).addTo(map);tidy()};
"""+h[b:]
r("{color:'#fff',weight:3,opacity:.9,className:'flow',interactive:false}","{color:'#fff',weight:3.4,opacity:.95,className:'flow',interactive:false,pane:'flow'}")
# ---- 選單 ----
r('<nav class="nav" id="nav" aria-label="頁面"></nav></div>','<button id="menu" aria-expanded="false" aria-controls="nav"><svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg>選單</button><nav class="nav" id="nav" aria-label="頁面"></nav></div>')
r("aria-current=\"${view===k}\">${ic(i)} ${t}</button>`","aria-current=\"${view===k}\">${ic(i)}<span>${t}</span></button>`")
r("top:$('header').offsetHeight,","top:MQ.matches?0:$('header').offsetHeight,")
r("function chrome(){","const menu=o=>{$('#nav').classList.toggle('open',o);$('#menu').setAttribute('aria-expanded',o)};addEventListener('click',e=>menu(!!e.target.closest('#menu')&&!$('#nav').classList.contains('open')));addEventListener('keydown',e=>{if(e.key==='Escape')menu(false)});\nfunction chrome(){")
open('page.html','w',encoding='utf8').write(h)
# 字型子集
d=open('data.json',encoding='utf8').read()
from fontTools import subset
cs=set(h+d)|set(map(chr,range(32,127)))
opt=subset.Options();opt.flavor='woff2';opt.layout_features=['kern','liga'];ft=subset.load_font('Iansui.ttf',opt)
miss=[c for c in cs if ord(c) not in ft.getBestCmap() and ord(c)>127];s=subset.Subsetter(opt);s.populate(text=''.join(cs));s.subset(ft);subset.save_font(ft,'../base/hand.woff2',opt)
import os;print('font',os.path.getsize('../base/hand.woff2'),'missing',''.join(miss))
