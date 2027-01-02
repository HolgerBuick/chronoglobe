// Seite und Programm: Netz zuerst, damit neue Stände sofort ankommen; ohne Netz aus dem Speicher.
// Datendateien (Adresse mit ?v=Stand): vom Gerät, aus dem Netz nur, wenn es diesen Stand noch nicht gibt.
const C='chronoglobe-27', D='chronoglobe-daten', DATEIEN=['./','/baukasten/aussehen.js','/baukasten/stand.js','/baukasten/menue.js','/baukasten/drehen.js','manifest.webmanifest','icon.svg','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(DATEIEN)))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('chronoglobe-')&&n!==C&&n!==D).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
async function datei(e,u){
 const c=await caches.open(D), da=await c.match(e.request.url);if(da)return da;
 try{const a=await fetch(e.request);
  if(a.ok){const k=a.clone();e.waitUntil(c.put(e.request.url,k).then(async()=>{for(const r of await c.keys())if(r.url!==e.request.url&&new URL(r.url).pathname===u.pathname)await c.delete(r)}))}
  return a;
 }catch(x){const alt=await c.match(e.request.url,{ignoreSearch:true});if(alt)return alt;throw x}   // ohne Netz lieber der alte Stand
}
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;
 if(u.searchParams.has('v'))return e.respondWith(datei(e,u));
 e.respondWith(fetch(e.request).then(a=>{if(a.ok){const k=a.clone();caches.open(C).then(c=>c.put(u.pathname,k))}return a}).catch(async()=>(await caches.match(u.pathname))||caches.match('./')))});
