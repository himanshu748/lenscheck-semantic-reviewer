"""The shared theme reaches live pages and self-contained exports."""
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
import threading

from lenscheck.review import diff as diff_pr
from lenscheck.server import serve

WEB = Path(__file__).resolve().parents[2] / "lenscheck" / "web"
PAGES = ("dashboard.html", "map.html", "viewer.template.html", "flow.template.html", "catalog.template.html")
LINK = '<link rel="stylesheet" href="theme.css">'


def test_pages_share_theme():
    for name in PAGES:
        html = (WEB / name).read_text(encoding="utf-8")
        assert LINK in html, name
        assert "--bg:" not in html, name


def test_exports_inline_theme():
    css = (WEB / "theme.css").read_text(encoding="utf-8")
    for name in PAGES[1:]:
        html = diff_pr.inline_scripts((WEB / name).read_text(encoding="utf-8"))
        assert LINK not in html, name
        assert "<style>" + css + "</style>" in html, name


def test_theme_is_served():
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), serve.make_handler(
        {"repo": "", "invariants": "", "token": "", "allowed": [], "base_path": "", "preload": {},
         "demos": {}, "demo_dir": ""}))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        c = HTTPConnection(*httpd.server_address, timeout=10)
        c.request("GET", "/theme.css")
        r = c.getresponse()
        assert r.status == 200
        assert "text/css" in r.getheader("Content-Type")
        assert r.read().decode() == (WEB / "theme.css").read_text(encoding="utf-8")
        c.close()
    finally:
        httpd.shutdown()
        httpd.server_close()
