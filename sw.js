// Coquille de l'appli : affichée depuis le téléphone, rafraîchie en arrière-plan.
const C='coquille-1',L=['./','manifest.webmanifest','icone-180.png','icone-192.png','polices/barlow-400.woff2','polices/barlow-500.woff2','polices/barlow-600.woff2','polices/barlow-sc-700.woff2'];
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.add(new Request('./',{cache:'reload'})).then(()=>Promise.allSettled(L.slice(1).map(u=>c.add(new Request(u,{cache:'reload'})))))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('coquille-')&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==location.origin||u.pathname.endsWith('/fiches.json'))return; // la page gère elle-même les fiches
  const cle=e.request.mode==='navigate'?'./':e.request;
  const net=fetch(e.request,{cache:'no-cache'}).then(async r=>{if(r.ok)await (await caches.open(C)).put(cle,r.clone());return r});
  e.waitUntil(net.catch(()=>{}));
  e.respondWith(caches.open(C).then(c=>c.match(cle)).then(r=>r||net));
});
