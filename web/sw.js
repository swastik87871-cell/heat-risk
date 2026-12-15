// Offline support: keep a copy of the app's own files so it opens without internet.
// Weather data is not cached here; app.js keeps the last forecast in localStorage.
const CACHE = "heat-risk-shell";

const SHELL = ["./", "index.html", "style.css", "engine.js", "app.js", "icon.svg", "manifest.webmanifest"];

self.addEventListener("install", e => {
  // Pre-cache the app on the first visit, so it opens offline even if never reloaded online.
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));

self.addEventListener("fetch", e => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin) return;  // APIs go straight to the network
  // Network first (so updates show at once), cache as the fallback when offline.
  e.respondWith(
    fetch(e.request)
      .then(res => {
        const copy = res.clone();
        caches.open(CACHE).then(c => c.put(e.request, copy));
        return res;
      })
      .catch(() => caches.match(e.request, { ignoreSearch: true }))
  );
});
