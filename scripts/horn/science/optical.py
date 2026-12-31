"""Start the local Ray Optics gallery without exposing a port beyond localhost."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys, webbrowser
class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Content-Security-Policy', "default-src 'self' blob: data: 'unsafe-inline' 'unsafe-eval'; connect-src 'self' data: blob:; frame-ancestors 'none'; object-src 'none'; base-uri 'self'")
        self.send_header('Referrer-Policy','no-referrer')
        super().end_headers()
    def log_message(self,fmt,*args):
        pass
    def do_GET(self):
        if self.headers.get('Host') != f'127.0.0.1:{self.server.server_port}':
            self.send_error(403)
            return
        super().do_GET()
if __name__=='__main__':
    site=Path(__file__).resolve().parent/'site'
    if not (site/'simulator'/'index.html').exists():
        raise SystemExit('Missing Ray Optics website-build package.')
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(site))) as server:
        url=f'http://127.0.0.1:{server.server_port}/simulator/?zh-CN#../cn/gallery/broken-pencil'
        print(url,flush=True)
        if '--test' not in sys.argv:
            print('Ray Optics is running on this PC. Close this window to stop.')
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
