/* 離線時把存好的檔案拿出來。存檔由頁面做（source/extra.js 的「離線版」） */
const ROOT=new URL('./',self.location.href).href;
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{
  const r=e.request,u=new URL(r.url);
  if(r.method!=='GET'||!u.href.startsWith(ROOT)||u.pathname.endsWith('/files.json')||u.pathname.endsWith('/sw.js'))return;
  /* 開頁面：有網路用最新版，4 秒沒回應或沒網路就用存好的 */
  if(r.mode==='navigate'){e.respondWith((async()=>{
    const c=await caches.open('trip'),saved=await c.match(ROOT+'index.html'),net=fetch(r);
    if(!saved)return net;
    net.catch(()=>{});
    try{const n=await Promise.race([net,new Promise((_,no)=>setTimeout(no,4000))]);return n.ok?n:saved}catch{return saved}
  })());return}
  /* 頁面自己在存檔（no-cache）時一定要拿網路上的 */
  if(r.cache==='no-cache'||r.cache==='no-store'){e.respondWith(fetch(r).catch(async x=>{const m=await (await caches.open('trip')).match(r,{ignoreSearch:true});if(m)return m;throw x}));return}
  e.respondWith(caches.open('trip').then(c=>c.match(r,{ignoreSearch:true,ignoreVary:true})).then(x=>x||fetch(r)));
});
