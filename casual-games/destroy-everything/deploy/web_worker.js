// Service worker of the web build (tools/finish_web_export.py fills in VERSION and FILES).
// One rule: a version is stored completely or not at all. The page never gets files of two versions.
//   first visit   the page loads normally, this worker stores the same version in the background
//   later visits  start from the store, also without a connection
//   new release   is stored next to the old one; it is switched on when all tabs are closed, at the
//                 next start, or when the player taps UPDATE (core/update_check.gd)
// Replaces Godot's own worker, which stores the big files later than the small ones and can mix versions.
const PREFIX = 'destroy-everything-';
const VERSION = PREFIX + '__VERSION__';
const FILES = __FILES__;

self.addEventListener('install', (event) => {
	// no-cache: ask the server again, so a file of the previous release can never slip in.
	event.waitUntil(caches.open(VERSION)
		.then((store) => store.addAll(FILES.map((file) => new Request(file, { cache: 'no-cache' }))))
		.catch((error) => caches.delete(VERSION).then(() => { throw error; })));
});

self.addEventListener('activate', (event) => {
	event.waitUntil(caches.keys().then((names) => Promise.all(names
		.filter((name) => name !== VERSION && (name.startsWith(PREFIX) || name.startsWith('Destroy Everythi')))
		.map((name) => caches.delete(name)))));
});

self.addEventListener('fetch', (event) => {
	const request = event.request;
	const home = new URL('./', self.location).href;
	const address = request.url.split(/[?#]/)[0];
	if (request.method !== 'GET' || !address.startsWith(home)) return;
	const file = address.slice(home.length) || 'index.html';
	if (!FILES.includes(file)) return;
	event.respondWith(caches.open(VERSION).then((store) => store.match(home + file)).then((found) => found || fetch(request)));
});

self.addEventListener('message', (event) => {
	if (event.origin !== self.origin || event.data !== 'update') return;
	event.waitUntil(self.skipWaiting().then(() => self.clients.claim()).then(() => self.clients.matchAll({ type: 'window' }))
		.then((pages) => Promise.all(pages.map((page) => page.navigate(page.url)))));
});
