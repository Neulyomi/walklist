import html
import http.server
import json
import os
import re
import socketserver
import sys
import urllib.parse
import urllib.request

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCAL_CACHE = {}


def load_dotenv(path):
    if not os.path.isfile(path):
        return
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            k, v = line.split('=', 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k and v and k not in os.environ:
                os.environ[k] = v


load_dotenv(os.path.join(ROOT_DIR, '.env'))


def strip_html(text):
    return html.unescape(re.sub(r'<[^>]+>', '', text or '')).strip()


def fetch_naver_local(query, display=3):
    client_id = os.environ.get('NAVER_CLIENT_ID', '').strip()
    client_secret = os.environ.get('NAVER_CLIENT_SECRET', '').strip()
    if not client_id or not client_secret:
        return {'configured': False, 'items': []}

    cache_key = (query, display)
    if cache_key in LOCAL_CACHE:
        return LOCAL_CACHE[cache_key]

    qs = urllib.parse.urlencode({
        'query': query,
        'display': min(5, max(1, display)),
        'sort': 'comment'  # 리뷰 많은 순
    })
    url = f'https://openapi.naver.com/v1/search/local.json?{qs}'
    req = urllib.request.Request(url, headers={
        'X-Naver-Client-Id': client_id,
        'X-Naver-Client-Secret': client_secret
    })
    try:
        with urllib.request.urlopen(req, timeout=4) as resp:
            raw = json.loads(resp.read().decode('utf-8'))
        items = [
            {
                'title': strip_html(it.get('title')),
                'category': (it.get('category') or '').split('>')[-1].strip(),
                'address': it.get('roadAddress') or it.get('address') or '',
                'link': it.get('link') or f"https://map.naver.com/p/search/{urllib.parse.quote(strip_html(it.get('title')))}"
            }
            for it in raw.get('items', [])
            if strip_html(it.get('title'))
        ]
        result = {'configured': True, 'items': items}
        LOCAL_CACHE[cache_key] = result
        return result
    except Exception as exc:
        return {'configured': True, 'error': str(exc), 'items': []}


class WalkListHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        '.geojson': 'application/geo+json; charset=utf-8',
        '.json': 'application/json; charset=utf-8',
        '.js': 'application/javascript; charset=utf-8',
        '.css': 'text/css; charset=utf-8',
        '.html': 'text/html; charset=utf-8',
        '.svg': 'image/svg+xml',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT_DIR, **kwargs)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == '/api/naver-local':
            params = urllib.parse.parse_qs(parsed.query)
            query = (params.get('query') or [''])[0].strip()
            display = int((params.get('display') or ['3'])[0])
            payload = fetch_naver_local(query, display) if query else {'configured': False, 'items': []}
            body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def log_message(self, format, *args):
        sys.stdout.write(f"[{self.log_date_time_string()}] {format % args}\n")
        sys.stdout.flush()


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8090
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    with http.server.ThreadingHTTPServer(('0.0.0.0', port), WalkListHandler) as httpd:
        has_naver = bool(os.environ.get('NAVER_CLIENT_ID') and os.environ.get('NAVER_CLIENT_SECRET'))
        mode_note = 'Naver Local API: ON' if has_naver else 'Naver Local API: OFF (optional .env)'
        print(f"WalkList Server started at http://localhost:{port} ({mode_note})", flush=True)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
