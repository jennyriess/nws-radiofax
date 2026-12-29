// Service worker: makes the viewer installable and usable offline.
// - App shell: cached on install, network-first so updates show up right away.
// - data/*.json: network-first, falls back to the last copy (so the app opens offline).
// - Archived charts (dated files, Eddie/storm sets): cache-first, they never change.
// - charts/latest/*: these files are overwritten in place, so network-first.
// - "Save offline" frames go in their own cache that the size trim never touches.
const VERSION = 'v8';
// The preview copy at /remix/ shares this site, so its caches get their own prefix.
const P = self.registration.scope.includes('/remix/') ? 'remix-' : '';
const SHELL = `${P}shell-${VERSION}`, DATA = P + 'data', CHARTS = P + 'charts', LATEST = P + 'latest', FONTS = P + 'fonts', SAVED = P + 'saved';
const KEEP = [SHELL, DATA, CHARTS, LATEST, FONTS, SAVED];
const SHELL_FILES = ['./', 'index.html', 'manifest.webmanifest', 'icons/rfb-192.png', 'icons/rfb-512.png',
  'icons/rfb-maskable-512.png', 'icons/rfb-touch-180.png', 'icons/rfb.svg'];
const MAX_CHARTS = 300;   // ~40 MB of browsed frames before the oldest are dropped

self.addEventListener('install', e => {
  e.waitUntil(caches.open(SHELL).then(c => c.addAll(SHELL_FILES)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) { const mine = P ? k.startsWith(P) : !k.startsWith('remix-'); if (mine && !KEEP.includes(k)) await caches.delete(k); }
    await self.clients.claim();
  })());
});

// Same file, ignoring the ?t= cache-buster the page adds.
const keyOf = req => { const u = new URL(req.url); u.search = ''; return u.href; };

async function networkFirst(req, cacheName) {
  const key = keyOf(req);
  try {
    // no-cache: always check with the server, so a new version shows up right away
    const fresh = req.mode === 'navigate' ? new Request(req.url, { cache: 'no-cache', credentials: 'same-origin' }) : new Request(req.url, { cache: 'no-cache', headers: req.headers, credentials: req.credentials });
    const res = await fetch(fresh);
    if (res.ok) (await caches.open(cacheName)).put(key, res.clone());
    return res;
  } catch (err) {
    const hit = await caches.match(key);
    if (hit) return hit;
    throw err;
  }
}

async function cacheFirst(req, cacheName, max) {
  const key = keyOf(req);
  const hit = await caches.match(key);
  if (hit) return hit;
  const res = await fetch(req);
  if (res.ok) {
    const c = await caches.open(cacheName);
    await c.put(key, res.clone());
    if (max) trim(c, max);
  }
  return res;
}

async function staleWhileRevalidate(req, cacheName) {
  const c = await caches.open(cacheName);
  const hit = await c.match(req);
  const net = fetch(req).then(res => { if (res.ok || res.type === 'opaque') c.put(req, res.clone()); return res; }).catch(() => hit);
  return hit || net;
}

async function trim(c, max) {
  const keys = await c.keys();
  for (let i = 0; i < keys.length - max; i++) await c.delete(keys[i]);   // oldest first
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  if (url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com') {
    e.respondWith(staleWhileRevalidate(req, FONTS));
    return;
  }
  if (url.origin !== location.origin) return;

  const scope = new URL(self.registration.scope).pathname;
  const path = url.pathname.startsWith(scope) ? url.pathname.slice(scope.length) : url.pathname;

  if (req.mode === 'navigate') {
    e.respondWith(networkFirst(req, SHELL).catch(() => caches.match(new URL('index.html', self.registration.scope).href)));
  } else if (path.startsWith('data/')) {
    e.respondWith(networkFirst(req, DATA));
  } else if (path.startsWith('charts/latest/')) {
    e.respondWith(networkFirst(req, LATEST));
  } else if (path.startsWith('charts/') || path.startsWith('eddie/') || path.startsWith('storms/')) {
    e.respondWith(cacheFirst(req, CHARTS, MAX_CHARTS));
  } else if (SHELL_FILES.includes(path)) {
    e.respondWith(networkFirst(req, SHELL));
  }
});

// "Save offline": the page sends a list of chart URLs; we fetch them into the
// SAVED cache and report progress back. Sending a new list replaces the old one.
self.addEventListener('message', e => {
  const msg = e.data || {};
  if (msg.type !== 'save-offline') return;
  const port = e.ports[0];
  e.waitUntil((async () => {
    const c = await caches.open(SAVED);
    const want = new Set(msg.urls.map(u => new URL(u, self.registration.scope).href));
    for (const k of await c.keys()) if (!want.has(k.url)) await c.delete(k);
    let done = 0, failed = 0;
    for (const u of want) {
      try {
        if (!(await c.match(u))) {
          const res = await fetch(u);
          if (!res.ok) throw new Error(res.status);
          await c.put(u, res);
        }
      } catch (err) { failed++; }
      done++;
      if (port && (done % 4 === 0 || done === want.size)) port.postMessage({ done, total: want.size, failed });
    }
  })());
});
