// Renders all promo pictures:  node tools/splash/render.js
//   art/boot_splash.png              Godot boot splash (Godot needs PNG; 256 colours with dithering keeps it small)
//   art/boot_background.webp         same picture without the sentence and the Godot logo (loading screen)
//   art/menu_background.webp         main menu background (burning city, square so it covers portrait and landscape)
//   art/icon/app_icon.png            512 px app icon (window, browser tab, project icon)
//   art/icon/android_*.png           Android launcher icon: 192 px legacy + adaptive layers (432 px)
//   docs/store/screenshots/play_icon_512.png     Play Store icon
//   docs/store/screenshots/play_feature_1024x500.png  Play Store feature graphic
// Needs Playwright (Chromium) and Python with Pillow.
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const here = __dirname;
const project = path.join(here, '..', '..');
const SHOTS = [
  // [page, query, viewport, file name in tmp, transparent]
  ['splash.html', '', [900, 1600], 'splash_full.png', false],
  ['splash.html', '?bare', [900, 1600], 'splash_bare.png', false],
  ['menu.html', '', [1600, 1600], 'menu.png', false],
  ['feature.html', '', [1024, 500], 'feature.png', false],
  ['icon.html', '?layer=full&size=512', [512, 512], 'icon_full.png', false],
  ['icon.html', '?layer=background&size=432', [432, 432], 'icon_background.png', false],
  ['icon.html', '?layer=foreground&size=432', [432, 432], 'icon_foreground.png', true],
  ['icon.html', '?layer=monochrome&size=432', [432, 432], 'icon_monochrome.png', true],
];
(async () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'promo-'));
  const browser = await chromium.launch();
  for (const [page_name, query, [w, h], name, transparent] of SHOTS) {
    const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    await page.goto('file://' + path.join(here, page_name) + query);
    await page.waitForSelector('body[data-ready]');
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(300);
    await page.locator('#stage').screenshot({ path: path.join(tmp, name), omitBackground: transparent });
    await page.close();
  }
  await browser.close();
  execFileSync('python3', ['-c', `
import os, sys
from PIL import Image
tmp, root = sys.argv[1], sys.argv[2]
art, store, icons = root + "/art", root + "/docs/store/screenshots", root + "/art/icon"
os.makedirs(icons, exist_ok=True)
def img(name, mode="RGB"): return Image.open(tmp + "/" + name).convert(mode)
img("splash_full.png").quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(art + "/boot_splash.png", optimize=True)
img("splash_bare.png").save(art + "/boot_background.webp", quality=90, method=6)
img("menu.png").save(art + "/menu_background.webp", quality=86, method=6)
img("feature.png").save(store + "/play_feature_1024x500.png", optimize=True)          # Play: 24-bit PNG or JPEG, no alpha
icon = img("icon_full.png")
icon.save(store + "/play_icon_512.png", optimize=True)                                # Play: 512 x 512 PNG
icon.save(icons + "/app_icon.png", optimize=True)
icon.resize((192, 192), Image.LANCZOS).save(icons + "/android_main_192.png", optimize=True)
img("icon_background.png").save(icons + "/android_background_432.png", optimize=True)
img("icon_foreground.png", "RGBA").save(icons + "/android_foreground_432.png", optimize=True)
img("icon_monochrome.png", "RGBA").save(icons + "/android_monochrome_432.png", optimize=True)
`, tmp, project], { stdio: 'inherit' });
  fs.rmSync(tmp, { recursive: true, force: true });
  for (const f of ['art/boot_splash.png', 'art/boot_background.webp', 'art/menu_background.webp', 'art/icon/app_icon.png', 'art/icon/android_main_192.png',
    'art/icon/android_foreground_432.png', 'art/icon/android_background_432.png', 'art/icon/android_monochrome_432.png',
    'docs/store/screenshots/play_icon_512.png', 'docs/store/screenshots/play_feature_1024x500.png']) console.log('wrote ' + f, fs.statSync(path.join(project, f)).size, 'bytes');
})();
