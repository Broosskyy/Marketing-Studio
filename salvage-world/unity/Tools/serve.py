"""Serve only an exported Unity player, with pre-compressed WASM headers."""
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from functools import partial
from argparse import ArgumentParser
import gzip

class Web(SimpleHTTPRequestHandler):
    def guess_type(self,path):
        return super().guess_type(path.removesuffix('.gz'))
    extensions_map={**SimpleHTTPRequestHandler.extensions_map,
                    '.wasm':'application/wasm','.js':'application/javascript',
                    '.data':'application/octet-stream','.json':'application/json'}
    def end_headers(self):
        if self.path.split('?')[0].endswith('.gz') and Path(self.translate_path(self.path)).is_file():
            self.send_header('Content-Encoding','gzip')
        self.send_header('Cache-Control','no-cache')
        self.send_header('X-Content-Type-Options','nosniff')
        super().end_headers()

def check(root):
    page=(root/'index.html').read_text()
    if '{{{' in page or 'createUnityInstance' not in page:
        raise ValueError('Kein exportiertes Unity-Template')
    for ext in ['loader.js','data.gz','framework.js.gz','wasm.gz']:
        file,=(root/'Build').glob('*.'+ext)
        if file.name not in page or file.stat().st_size==0:
            raise ValueError(file)
        if ext.endswith('gz'):
            with gzip.open(file) as f:
                head=f.read(4)
                if ext=='wasm.gz' and head!=b'\0asm':
                    raise ValueError('WASM fehlt')
                while f.read(65536):
                    pass

if __name__=='__main__':
    args=ArgumentParser()
    args.add_argument('--port',type=int,default=3000)
    args.add_argument('--bind',default='127.0.0.1')
    args.add_argument('--check',action='store_true')
    cfg=args.parse_args()
    root=Path(__file__).resolve().parents[1]/'Builds/Web'
    check(root)
    if not cfg.check:
        ThreadingHTTPServer((cfg.bind,cfg.port),partial(Web,directory=root)).serve_forever()
