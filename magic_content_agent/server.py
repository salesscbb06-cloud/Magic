#!/usr/bin/env python3
"""
✨ Universal Magic Content Agent — Standalone HTTP Server
Default URL: http://127.0.0.1:8890
"""

import json
import mimetypes
import os
import sys
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

AGENT_DIR = os.path.dirname(os.path.abspath(__file__))
if AGENT_DIR not in sys.path:
    sys.path.insert(0, AGENT_DIR)

from engine import (
    WORKSPACE_DIR,
    analyze_and_recommend,
    generate_production_prompt,
    get_config_status,
    get_job,
    list_projects,
    render_image,
    save_config,
    start_video_render,
)

PORT = int(os.environ.get("MAGIC_AGENT_PORT", "8890"))
INDEX_HTML_PATH = os.path.join(AGENT_DIR, "index.html")


class MagicAgentHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send_json(self, data: dict, status: int = 200):
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        if length <= 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path in ("/", "/index.html"):
            with open(INDEX_HTML_PATH, "rb") as f:
                html = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        if path == "/health":
            return self._send_json({"ok": True, "service": "universal-magic-content-agent", "port": PORT})

        if path == "/api/config":
            return self._send_json(get_config_status())

        if path == "/api/projects":
            return self._send_json(list_projects())

        if path == "/api/job":
            qs = parse_qs(parsed.query)
            jid = (qs.get("id") or [""])[0]
            return self._send_json(get_job(jid))

        if path == "/api/file":
            qs = parse_qs(parsed.query)
            slug = os.path.basename((qs.get("slug") or [""])[0])
            name = os.path.basename((qs.get("name") or [""])[0])
            fpath = os.path.join(WORKSPACE_DIR, slug, name)
            if not slug or not name or not os.path.isfile(fpath):
                self.send_response(404)
                self.end_headers()
                return
            ctype = mimetypes.guess_type(fpath)[0] or "application/octet-stream"
            with open(fpath, "rb") as f:
                blob = f.read()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(blob)))
            self.end_headers()
            self.wfile.write(blob)
            return

        self._send_json({"ok": False, "error": "Not found"}, 404)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            body = self._read_json()
            if path == "/api/config":
                return self._send_json(save_config(body))
            if path == "/api/analyze":
                return self._send_json(analyze_and_recommend(body))
            if path == "/api/generate-prompt":
                return self._send_json(generate_production_prompt(body))
            if path == "/api/render-image":
                return self._send_json(render_image(body))
            if path == "/api/render-video":
                return self._send_json(start_video_render(body))
            self._send_json({"ok": False, "error": "Not found"}, 404)
        except Exception as e:
            traceback.print_exc()
            self._send_json({"ok": False, "error": str(e)}, 500)


def main():
    print("=" * 72)
    print(f"✨ Universal Magic Content Agent running at http://127.0.0.1:{PORT}")
    print("=" * 72)
    server = ThreadingHTTPServer(("127.0.0.1", PORT), MagicAgentHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()


if __name__ == "__main__":
    main()
