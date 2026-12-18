const CACHE='ggsr-language-780-extension-20261218-label';
const ASSETS=['./index.html','./lessons.json','./manifest.json','./icon-192.png','./icon-512.png','./cover.jpg','./language-share.png','./global-cover.jpg','./course-780.json','./course.js','./course.css','./extension.html'];
const scoped=a=>new URL(a,self.registration.scope).href;
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS.map(a=>new Request(scoped(a),{cache:'reload'}))))));
// No skipWaiting: existing sessions retain their current app until closed.
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{const url=new URL(e.request.url);if(e.request.method!=='GET'||!url.href.startsWith(self.registration.scope))return;
// Let this standalone diagnostic page load from the network, not the cached app shell.
if(url.pathname===new URL(scoped('./GGSR333_oldphone_test_v2.html')).pathname)return;
const base=scoped('./');const daily=url.pathname===new URL(scoped('./lessons.json')).pathname;const nav=e.request.mode==='navigate';const asset=ASSETS.find(a=>scoped(a)===url.href);
if(!daily&&!nav&&!asset)return;
e.respondWith((async()=>{const c=await caches.open(CACHE);
if(daily){try{const r=await fetch(e.request);if(r.ok){await c.put(scoped('./lessons.json'),r.clone());return r;}return await c.match(scoped('./lessons.json'))||r;}catch{return await c.match(scoped('./lessons.json'))||Response.error();}}
// Version-matched shell and course assets; do not mix cached old scripts with new HTML.
const key=nav?(url.pathname===new URL(scoped('./extension.html')).pathname?scoped('./extension.html'):scoped('./index.html')):scoped(asset);return await c.match(key)||Response.error();})());});
