// Retacitos: la app abre sin internet. Los datos viven en el equipo y en GitHub, no aquí.
const APP='retacitos-app-v1';
const SHELL=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png','vendor/react.production.min.js','vendor/react-dom.production.min.js','vendor/htm.umd.js'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(APP).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==APP).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==location.origin)return;
  // red primero (para recibir arreglos), copia guardada si no hay señal
  e.respondWith(fetch(e.request,{cache:'no-cache'}).then(r=>{if(r.ok){const cp=r.clone();caches.open(APP).then(c=>c.put(e.request,cp))}return r}).catch(()=>caches.match(e.request).then(r=>r||caches.match('index.html'))));
});
