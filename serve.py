"""Serve this folder at http://localhost:8000/ and open the browser. GapLens needs a web server (not a double-clicked file)
because the page starts a Web Worker and loads gaplens.zip. Stop with Ctrl+C or by closing the window."""

import functools
import http.server
import sys
import threading
import webbrowser
from pathlib import Path

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000


class Handler(http.server.SimpleHTTPRequestHandler):
    # Windows sometimes maps .js to text/plain in the registry, which browsers refuse for workers
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".html": "text/html", ".zip": "application/zip", ".json": "application/json", ".wasm": "application/wasm"}

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Handler, directory=str(here)))
    url = f"http://localhost:{PORT}/"
    print(f"GapLens is served at {url}  (keep this window open; Ctrl+C to stop)", flush=True)
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
