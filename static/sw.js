// Rumavi como app: guarda as telas já abertas para abrir mesmo sem internet.
const CACHE = 'rumavi-v2';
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

// Lembretes: o aviso chega vazio; eu busco o texto no servidor e mostro.
self.addEventListener('push', (e) => {
  e.waitUntil((async () => {
    let itens = [];
    try {
      const c = await caches.open('rumavi-push');
      const m = await c.match('/push-id');
      const t = m ? await m.text() : '';
      const r = await fetch('/api/avisos?t=' + encodeURIComponent(t), { cache: 'no-store' });
      if (r.ok) itens = await r.json();
    } catch (err) {}
    if (!Array.isArray(itens) || !itens.length) itens = [{ titulo: 'Rumavi', texto: 'Você tem um lembrete.', url: '/painel' }];
    for (const it of itens) {
      await self.registration.showNotification(it.titulo || 'Rumavi', { body: it.texto || '', icon: '/icon-192.png', badge: '/icon-192.png', tag: it.tag || undefined, data: { url: it.url || '/painel' } });
    }
  })());
});
self.addEventListener('notificationclick', (e) => {
  e.notification.close();
  const url = (e.notification.data && e.notification.data.url) || '/painel';
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then((ls) => {
    for (const c of ls) { if ('focus' in c) { c.navigate(url).catch(() => {}); return c.focus(); } }
    return self.clients.openWindow(url);
  }));
});
