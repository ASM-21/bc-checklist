// Service worker: keeps the app working offline after the first visit.
//
// - App files are served from the cache first; the cache is named after
//   VERSION, a hash of every other file in site/ (python -m src.site_version).
// - The unit list (data/) is fetched from the network first, so a new list
//   shows up when online, and falls back to the cache when offline.
// - A new version waits until the page asks it to take over (the "Reload now"
//   banner). It never touches saved collections: those live in IndexedDB or
//   localStorage, which this file does not open.

const VERSION = "4fffec2b54ed6bb8";
const CACHE = `bc-checklist-${VERSION}`;
const FILES = [
  "./",
  "index.html",
  "app.css",
  "manifest.webmanifest",
  "icon.svg",
  "app/contract.js",
  "app/main.js",
  "app/migrate.js",
  "app/model.js",
  "app/store.js",
  "app/validate.js",
  "data/PROVENANCE.json",
  "data/units.json",
];

// cache: "reload" skips the browser's HTTP cache, so a new version never
// stores an older copy of a file that the HTTP cache still holds.
self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(FILES.map((f) => new Request(f, { cache: "reload" })))));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith("bc-checklist-") && k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("message", (event) => {
  if (event.data && event.data.type === "SKIP_WAITING") self.skipWaiting();
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  const url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== self.location.origin) return;
  if (url.pathname.includes("/data/")) {
    event.respondWith(
      fetch(req).then((resp) => {
        if (resp.ok) {
          const copy = resp.clone();
          caches.open(CACHE).then((cache) => cache.put(req, copy));
        }
        return resp;
      }).catch(() => caches.match(req, { ignoreSearch: true })),
    );
    return;
  }
  event.respondWith(
    caches.match(req, { ignoreSearch: true }).then((hit) => hit || fetch(req)),
  );
});
