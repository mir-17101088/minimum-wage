"""flow_common.py: shared helpers of sketch_flow.py and g1_flow.py (Playwright, Python, channel="chrome"): a static server for site/, check(), and a Page
wrapper that opens the page with ?test and waits for one game to go live."""
import http.server
import pathlib
import socketserver
import threading

SITE = pathlib.Path(__file__).resolve().parents[2]
VIEWPORTS = [(320, 568, True), (1440, 900, False)]

results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + str(detail)) if (detail and not ok) else ""), flush=True)


def serve():
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=str(SITE), **k)

        def log_message(self, *a):
            pass

    socketserver.ThreadingTCPServer.allow_reuse_address = True
    socketserver.ThreadingTCPServer.request_queue_size = 128  # the default backlog of 5 refuses connections when a page opens many requests at once
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), H)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


class Page:
    def __init__(self, b, base, vw, vh, touch, query="", game="g1", reduced=False):
        self.touch = touch
        self.g = game
        self.sec = "game1" if game == "g1" else "game2"
        self.ctx = b.new_context(viewport={"width": vw, "height": vh}, has_touch=touch, is_mobile=touch, device_scale_factor=1,
                                reduced_motion="reduce" if reduced else "no-preference")
        self.pg = self.ctx.new_page()
        self.errs = []
        self.pg.on("pageerror", lambda e: self.errs.append(str(e)))
        self.pg.on("console", lambda m: self.errs.append(m.text) if m.type == "error" else None)
        self.pg.goto(base + "/index.html?test" + query, wait_until="load")
        live = "(id) => document.getElementById(id).classList.contains('is-live')"
        start = "window.__MW__.start()" if game == "g1" else "window.__MW__.startG2()"
        for attempt in range(3):  # the lazy start can miss a scroll that lands before the observer is attached: scroll again, then use the QA start hook
            self.pg.evaluate("(id) => { window.scrollTo(0, 0); document.getElementById(id).scrollIntoView(); }", self.sec)
            if attempt == 2:
                self.pg.evaluate(start)
            try:
                self.pg.wait_for_function(live, arg=self.sec, timeout=5000)
                break
            except Exception:  # noqa: BLE001
                if attempt == 2:
                    raise

    def snap(self):
        return self.pg.evaluate("window.__MW__.get%sSnap()" % self.g.upper())

    def stop(self):
        return self.snap()["stop"]

    def tap(self, sel):
        el = self.pg.locator(sel).first
        el.scroll_into_view_if_needed()
        if self.touch:
            el.tap()
        else:
            el.click()

    def tap_at(self, x, y):
        if self.touch:
            self.pg.touchscreen.tap(x, y)
        else:
            self.pg.mouse.click(x, y)

    def close(self):
        self.ctx.close()
