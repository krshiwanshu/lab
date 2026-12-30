"""Serve source files and render Markdown on each request. Local development only."""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit, urlunsplit

from jinja2 import TemplateError
from yaml import YAMLError

from blog import Blog, ROOT


class PreviewHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, drafts=False, **kwargs):
        self.drafts = drafts
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_head(self):
        request = urlsplit(self.path)
        path = unquote(request.path)
        if path == "/techblog" or path.startswith("/techblog/"):
            if not path.endswith("/") and not path.endswith((".html", ".xml")):
                self.send_response(301)
                self.send_header("Location", urlunsplit(("", "", request.path + "/", request.query, "")))
                self.end_headers()
                return None
            route = path.lstrip("/") + ("index.html" if path.endswith("/") else "")
            try:
                pages = Blog(base_path="", drafts=self.drafts).pages()
                document = pages.get(route)
                if document is None:
                    self.send_error(404, "Engineering note not found")
                    return None
            except (ValueError, KeyError, TypeError, OSError, TemplateError, YAMLError) as error:
                self.send_error(500, "Markdown content error", str(error))
                return None
            data = document.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/atom+xml; charset=utf-8" if route.endswith(".xml") else "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(data)
            return None
        return super().send_head()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=5555)
    parser.add_argument("--drafts", action="store_true", help="Include draft notes in local preview only")
    options = parser.parse_args()
    handler = partial(PreviewHandler, drafts=options.drafts)
    with ThreadingHTTPServer(("127.0.0.1", options.port), handler) as server:
        print(f"Portfolio + Techblogs: http://localhost:{options.port} (edit and refresh)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
