const CACHE='ggsr-language-08-cover3';
const ASSETS=['./index.html','./lessons.json','./manifest.json','./icon-192.png','./icon-512.png','./cover.jpg','./language-share.png','./global-cover.jpg'];
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS.map(a=>new Request(a,{cache:'reload'}))).then(()=>self.skipWaiting()))));
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||!e.request.url.startsWith(self.registration.scope))return;e.respondWith((async()=>{const c=await caches.open(CACHE);try{const r=await fetch(e.request);if(r.ok)await c.put(e.request,r.clone());return r;}catch{return await c.match(e.request)||(e.request.mode==='navigate'?await c.match('./index.html'):null)||Response.error();}})());});
