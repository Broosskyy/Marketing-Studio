"""Location scouting with a fixed game clock. Only the viewpoint / spawn is staged."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
views = [
    ('Nordwerk', 0, -62, -.48, .16),
    ('Hafen', 24, 76, 2.71, .12),
    ('Palmenhain', -66, 0, -1.72, .09),
    ('Skyline', 72, -24, .69, .08),
    ('Azure', 0, -4, .04, .12),
]
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--enable-unsafe-swiftshader'])
    page = browser.new_page(viewport={'width': 1120, 'height': 660})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda e: errors.append(e.text[:600]) if e.type == 'error' else None)
    page.set_content((ROOT/'DESTROY ALL.html').read_text().replace('requestAnimationFrame(frame)', 'void 0'))
    for name,x,z,yaw,pitch in views:
        page.evaluate('''([x,z,yaw,pitch]) => {
            play(true)
            S[0]=cameraX=lastX=x
            S[1]=cameraZ=lastZ=z
            scene.fog.color.copy(atmosphere[districts.indexOf(district(x,z))])
            core.orbit(1,yaw,pitch-.34,9.46)
            core.control(.01,0,0,0,0,1)
            frame(last+95)
        }''', [x,z,yaw,pitch])
        page.screenshot(path=str(ROOT/'Screenshots'/(name+'.png')),timeout=90000)
        assert not errors,errors
        print(name)
    browser.close()
