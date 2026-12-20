// Renders the start image:  node tools/splash/render.js
// art/boot_splash.png      Godot boot splash (Godot needs PNG; 256 colours with dithering keeps it small)
// art/boot_background.webp same picture without the sentence and the Godot logo, used by the loading screen
// Needs Playwright (Chromium) and Python with Pillow.
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const here = __dirname;
const art = path.join(here, '..', '..', 'art');
(async () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'splash-'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 900, height: 1600 }, deviceScaleFactor: 1 });
  for (const [query, name] of [['', 'full.png'], ['?bare', 'bare.png']]) {
    await page.goto('file://' + path.join(here, 'splash.html') + query);
    await page.waitForSelector('body[data-ready]');
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(300);
    await page.locator('#stage').screenshot({ path: path.join(tmp, name) });
  }
  await browser.close();
  execFileSync('python3', ['-c', `
import sys
from PIL import Image
tmp, art = sys.argv[1], sys.argv[2]
full = Image.open(tmp + "/full.png").convert("RGB")
full.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(art + "/boot_splash.png", optimize=True)
Image.open(tmp + "/bare.png").convert("RGB").save(art + "/boot_background.webp", quality=90, method=6)
`, tmp, art], { stdio: 'inherit' });
  fs.rmSync(tmp, { recursive: true, force: true });
  for (const f of ['boot_splash.png', 'boot_background.webp']) console.log('wrote art/' + f, fs.statSync(path.join(art, f)).size, 'bytes');
})();
