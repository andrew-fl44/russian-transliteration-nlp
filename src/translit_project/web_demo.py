"""Tiny local web demo for the trained transliteration model.

Run:
    python -m src.translit_project.web_demo --port 8010
Then open:
    http://127.0.0.1:8010
"""

from __future__ import annotations

import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from .model import MODEL_PATH, load_model, predict_one

MODEL = load_model(MODEL_PATH)

PAGE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Russian Transliteration Demo</title>
<style>
body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif; background: #f4f7fb; color: #17212b; }
main { max-width: 860px; margin: 56px auto; padding: 0 24px; }
.panel { background: white; border: 1px solid #d9e2ec; border-radius: 18px; padding: 34px; box-shadow: 0 18px 45px rgba(31,58,95,.10); }
h1 { margin: 0 0 8px; font-size: 42px; color: #1f3a5f; }
p { color: #5f6973; font-size: 18px; line-height: 1.5; }
form { display: flex; gap: 12px; margin-top: 28px; }
input { flex: 1; font-size: 22px; padding: 16px 18px; border: 1px solid #b8c6d1; border-radius: 12px; }
button { font-size: 18px; padding: 0 22px; border: 0; border-radius: 12px; color: white; background: #2e5e7e; cursor: pointer; }
.result { margin-top: 26px; padding: 22px; background: #eef5f9; border-radius: 14px; font-size: 28px; color: #1f3a5f; font-weight: 700; }
.examples { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 22px; }
.examples a { color: #2e5e7e; background: #eef5f9; border-radius: 999px; padding: 9px 13px; text-decoration: none; }
</style>
</head>
<body>
<main>
  <section class="panel">
    <h1>Russian-to-English Transliteration</h1>
    <p>Enter a Russian word or phrase. The trained character-context model returns Latin transliteration.</p>
    <form method="get">
      <input name="q" value="__QUERY__" placeholder="Example: русский язык" autofocus>
      <button>Transliterate</button>
    </form>
    __RESULT__
    <div class="examples">
      <a href="/?q=школа">школа</a>
      <a href="/?q=русский язык">русский язык</a>
      <a href="/?q=Москва">Москва</a>
      <a href="/?q=хороший">хороший</a>
    </div>
  </section>
</main>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        query = parse_qs(urlparse(self.path).query).get("q", [""])[0].strip()
        result = ""
        if query:
            pred = predict_one(MODEL, query)
            result = f'<div class="result">{escape(query)} -> {escape(pred)}</div>'
        body = PAGE.replace("__QUERY__", escape(query)).replace("__RESULT__", result).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        return


def main():
    parser = argparse.ArgumentParser(description="Run the transliteration browser demo")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    server = HTTPServer(("127.0.0.1", args.port), Handler)
    print(f"Demo running at http://127.0.0.1:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
