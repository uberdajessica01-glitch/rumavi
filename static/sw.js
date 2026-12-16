// Rumavi como app: guarda as telas já abertas para abrir mesmo sem internet.
const CACHE = 'rumavi-v1';
self.addEventListener('install', (e) => {
  self.skipWaiting();
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(['/entrar', '/icon.svg', '/icon-192.png', '/manifest.webmanifest', '/instalar.js']).catch(() => {})));
});
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const r = e.request;
  const u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== self.location.origin || u.pathname.indexOf('/api/') === 0) return;
  e.respondWith(fetch(r).then((res) => {
    if (res.ok && !res.redirected && res.type === 'basic') { const cp = res.clone(); caches.open(CACHE).then((c) => c.put(r, cp)); }
    return res;
  }).catch(() => caches.match(r).then((m) => m || caches.match('/entrar'))));
});
