// Minimal service worker: gjør siden installerbar som app. Lagrer ingenting – data hentes alltid ferskt.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', () => {});
