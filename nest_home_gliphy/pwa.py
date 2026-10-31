"""NestERP as an installable app (PWA) on a phone.

The manifest and icons are plain assets (public/pwa). The service worker cannot be:
a worker only controls pages at or below its own path, so it has to be served from
the site root, and Frappe will not serve a .js file from an app's www folder. This
page renderer (hooks.page_renderer) serves it at /nest-sw.js instead.
"""

from werkzeug.wrappers import Response

from frappe.website.page_renderers.base_renderer import BaseRenderer

SERVICE_WORKER_PATH = "nest-sw.js"

# Never caches anything: every request goes to the network exactly as before. It only
# answers a page load when the phone is offline, with a short message instead of the
# browser's error page. Browsers want a worker that handles page loads before they offer
# "Install app".
SERVICE_WORKER = """
self.addEventListener("install", function () { self.skipWaiting(); });
self.addEventListener("activate", function (event) { event.waitUntil(self.clients.claim()); });
self.addEventListener("fetch", function (event) {
	if (event.request.mode !== "navigate") return;
	event.respondWith(fetch(event.request).catch(function () {
		return new Response(
			"<!doctype html><meta name=viewport content='width=device-width'>" +
			"<body style='font-family:sans-serif;padding:24px;color:#4a6580'>" +
			"<h3>No connection</h3><p>NestERP needs the internet. Check your signal and try again.</p></body>",
			{ headers: { "Content-Type": "text/html" } }
		);
	}));
});
"""


class ServiceWorkerPage(BaseRenderer):
	def can_render(self):
		return self.path == SERVICE_WORKER_PATH

	def render(self):
		response = Response(SERVICE_WORKER, mimetype="application/javascript")
		# Browsers check the worker for updates; never let a cache hold an old one.
		response.headers["Cache-Control"] = "no-cache"
		return response
