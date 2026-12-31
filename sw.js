// Netz zuerst, damit neue Stände sofort ankommen; ohne Netz aus dem Speicher.
const C='chronoglobe-20', DATEIEN=['./','/baukasten/aussehen.js','/baukasten/stand.js','/baukasten/menue.js','manifest.webmanifest','icon.svg','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(DATEIEN)))});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;
 e.respondWith(fetch(e.request).then(a=>{if(a.ok){const k=a.clone();caches.open(C).then(c=>c.put(u.pathname,k))}return a}).catch(async()=>(await caches.match(u.pathname))||caches.match('./')))});
