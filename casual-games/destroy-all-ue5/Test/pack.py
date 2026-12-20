"""Bundle the complete playtest, without a network dependency."""
import base64
from pathlib import Path

root = Path(__file__).resolve().parent
game = (root / 'game.js').read_text()
for marker, name in [('DISTRICT', 'district'), ('RIG', 'sentinel'),
                     ('OPTICS', 'optics'), ('FEEDBACK', 'feedback'), ('MIXER', 'mixer'), ('EVENTS','events'), ('WORKSHOP','workshop'), ('TOUCH','touch'), ('NIGHT','night'), ('SURGE','surge'), ('TRANSIT','transit')]:
    game = game.replace(f'/*{marker}*/', (root / f'{name}.js').read_text())
game = game.replace('WASM_DATA', base64.b64encode((root / 'city.wasm').read_bytes()).decode())
template = (root / 'shell.html').read_text()
page = template.replace('/*LIB*/', (root / 'three.min.js').read_text())
(root.parent / 'DESTROY ALL.html').write_text(page.replace('/*GAME*/', game))
