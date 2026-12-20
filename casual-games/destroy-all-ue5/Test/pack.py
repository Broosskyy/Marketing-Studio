from pathlib import Path
import base64
p=Path
p('../DESTROY ALL.html').write_text(p('shell.html').read_text().replace('/*LIB*/',p('three.min.js').read_text()).replace('/*GAME*/',p('game.js').read_text().replace('WASM_DATA',base64.b64encode(p('city.wasm').read_bytes()).decode())))
