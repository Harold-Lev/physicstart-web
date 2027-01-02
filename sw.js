'use strict';
const build='ps-shell-6.2.0',books='ps-public-lessons';
const extra=['math52','calc','unitdata','units','csv52','graph','pad','flash'].map(k=>'/'+k+'.js?v=57');
const assets=['/tools-offline.html','/kit.css?v=57','/kit.js?v=57','/five.js?v=62','/offline.html','/app.webmanifest','/bulb192.png','/bulb512.png','/theme.css?v=57','/five.css?v=57','/ink.woff?v=4','/notation.woff?v=46','/offline.js?v=57'];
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
  // Old downloaded lessons contain the release number from the day they were saved.
  if(['/theme.css','/five.css','/offline.js'].includes(u.pathname)&&/^\?v=(50|51|52)$/.test(u.search)){
    e.respondWith((async()=>await caches.match(u.pathname+'?v=57',{cacheName:build})||fetch(req))());return;
  }
  if(assets.includes(u.pathname+u.search)){
    e.respondWith((async()=>await caches.match(req,{cacheName:build})||fetch(req))());return;
  }
  if(extra.includes(u.pathname+u.search)){
    e.respondWith((async()=>{
      const cache=await caches.open(build),local=await cache.match(req);
      if(local)return local;
      const r=await fetch(new Request(req.url,{credentials:'omit',redirect:'error'}));
      if(r.ok&&r.headers.get('Content-Type')?.startsWith('application/javascript')){
        try{await cache.put(req,r.clone())}catch{}
      }
      return r;
    })());return;
  }
  if(u.pathname.startsWith('/lab60/')||u.pathname.startsWith('/lab62/')){
    e.respondWith((async()=>{
      const c=await caches.open(build);
      try{const r=await fetch(req,{cache:'no-cache',credentials:'omit'});
        if(r.ok && /javascript|text\/css|image\/png|image\/svg/.test(r.headers.get('Content-Type')))await c.put(req,r.clone()).catch(()=>{});
        return r
      }catch{ return await c.match(req)||Response.error() }
    })());return;
  }
  const fallback=u.pathname==='/'&&u.searchParams.get('p')==='tools'?'/tools-offline.html':'/offline.html';
  if(req.mode==='navigate')e.respondWith(fetch(req).catch(()=>caches.match(fallback,{cacheName:build})));
});
