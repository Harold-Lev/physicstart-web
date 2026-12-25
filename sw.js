'use strict';
const build='ps-shell-5.0.1',books='ps-public-lessons';
const assets=['/offline.html','/app.webmanifest','/bulb192.png','/bulb512.png','/theme.css?v=50','/five.css?v=50','/ink.woff?v=4','/notation.woff?v=46','/offline.js?v=50'];
self.addEventListener('install',e=>e.waitUntil((async()=>{
  const cache=await caches.open(build);
  await cache.addAll(assets.map(url=>new Request(url,{credentials:'omit',cache:'reload'})));
  await self.skipWaiting();
})()));
self.addEventListener('activate',e=>e.waitUntil((async()=>{
  for(const key of await caches.keys())if(key.startsWith('ps-shell-')&&key!==build)await caches.delete(key);
  await self.clients.claim();
})()));
self.addEventListener('fetch',e=>{
  const req=e.request,u=new URL(req.url);
  if(u.origin!==self.location.origin||req.method!=='GET')return;
  if(/^\/saved-(10|11|12)-[0-9]{1,4}\.html$/.test(u.pathname)&&!u.search){
    e.respondWith((async()=>await (await caches.open(books)).match(req)||await caches.match('/offline.html'))());return;
  }
  if(assets.includes(u.pathname+u.search)){
    e.respondWith(fetch(req).catch(()=>caches.match(req,{cacheName:build})));return;
  }
  if(req.mode==='navigate')e.respondWith(fetch(req).catch(()=>caches.match('/offline.html',{cacheName:build})));
});
