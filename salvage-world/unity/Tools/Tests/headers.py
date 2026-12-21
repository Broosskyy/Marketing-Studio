from pathlib import Path
import tempfile,sys,gzip,threading,urllib.request
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from serve import ThreadingHTTPServer,partial,Web
with tempfile.TemporaryDirectory() as d:
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Web,directory=d))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        for ext,typ in [('wasm.gz','application/wasm'),('data.gz','application/octet-stream'),
                        ('framework.js.gz','application/javascript'),('loader.js','application/javascript')]:
            data=b'header test only'
            packed=ext.endswith('.gz')
            name='sample.'+ext
            (Path(d)/name).write_bytes(gzip.compress(data) if packed else data)
            with urllib.request.urlopen(f'http://127.0.0.1:{server.server_port}/{name}?test=1') as resp:
                assert resp.headers.get_content_type()==typ
                assert resp.headers.get('Content-Encoding')==('gzip' if packed else None)
                assert (gzip.decompress(resp.read()) if packed else resp.read())==data
    finally:
        server.shutdown()
        server.server_close()
print('4 HTTP response checks passed')
