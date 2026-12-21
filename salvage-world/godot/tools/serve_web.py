"""HTTP server for the private preview. Serve precompressed WASM when available."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import shutil

BUILD = Path(__file__).resolve().parents[1] / "build" / "web"


class PreviewHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BUILD, **kwargs)

    def send_head(self):
        path = Path(self.translate_path(self.path))
        if path.name == "index.wasm" and "gzip" in self.headers.get("Accept-Encoding", ""):
            cached = path.with_suffix(".wasm.gz")
            if cached.is_file() and cached.stat().st_mtime >= path.stat().st_mtime:
                encoded = cached.open("rb")
                self.send_response(200)
                self.send_header("Content-Type", "application/wasm")
                self.send_header("Content-Encoding", "gzip")
                self.send_header("Vary", "Accept-Encoding")
                self.send_header("Content-Length", str(os.fstat(encoded.fileno()).st_size))
                self.end_headers()
                return encoded
        return super().send_head()

    def copyfile(self, source, outputfile):
        try:
            shutil.copyfileobj(source, outputfile)
        except (BrokenPipeError, ConnectionResetError):
            pass


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 3000), PreviewHandler).serve_forever()
