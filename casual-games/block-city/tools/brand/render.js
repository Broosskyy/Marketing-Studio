// Icon set, boot splash, start picture and Play preview:
//   1. xvfb-run -a godot --path . --rendering-driver opengl3 --script res://tools/brand/pictures.gd -- FOLDER
//   2. node tools/brand/render.js FOLDER
// Needs Playwright (Chromium) and Python with Pillow.
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const path = require('path');
const raw = path.resolve(process.argv[2]), project = path.join(__dirname, '..', '..');
(async () => {
  const browser = await chromium.launch();
  await Promise.all(['icon_full', 'icon_background', 'icon_foreground', 'icon_monochrome', 'feature', 'splash'].map(async (view) => {
    const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
    await page.goto('file://' + path.join(__dirname, 'art.html') + `?view=${view}&raw=${raw}`);
    await page.waitForSelector('body[data-ready]');
    await page.locator('#stage').screenshot({ path: path.join(raw, view + '.png'), omitBackground: true });
  }));
  await browser.close();
  execFileSync('python3', ['-c', `
import os, sys
from PIL import Image
raw, root = sys.argv[1:]
icons, store = root + "/art/icon/", root + "/docs/store/screenshots/"
os.makedirs(icons, exist_ok=True); os.makedirs(store, exist_ok=True)
img = lambda name, mode="RGB": Image.open(raw + "/" + name + ".png").convert(mode)
icon = img("icon_full")
icon.save(icons + "app_icon.png", optimize=True); icon.save(store + "play_icon_512.png", optimize=True)
for name, n in (("android_main_192", 192), ("web_144", 144), ("web_180", 180), ("web_512", 512)): icon.resize((n, n), Image.LANCZOS).save(icons + name + ".png", optimize=True)
img("icon_background").save(icons + "android_background_432.png", optimize=True)
img("icon_foreground", "RGBA").save(icons + "android_foreground_432.png", optimize=True)
shape = img("icon_monochrome", "RGBA"); a = shape.getchannel("A"); light = shape.convert("L")
out = Image.new("RGBA", shape.size, (255, 255, 255, 0))                     # Android colours it itself: only the transparency counts
out.putalpha(Image.composite(light.point(lambda v: 70 + v * 185 // 255), Image.new("L", shape.size, 0), a)); out.save(icons + "android_monochrome_432.png", optimize=True)
img("splash").quantize(colors=256, dither=Image.Dither.FLOYDSTEINBERG).save(root + "/art/boot_splash.png", optimize=True)
img("feature").save(store + "play_feature_1024x500.png", optimize=True)
img("feature").resize((1200, 586), Image.LANCZOS).save(root + "/deploy/share.jpg", quality=88)
img("city_wide").resize((1600, 900), Image.LANCZOS).save(root + "/art/city/start_wide.webp", quality=88, method=6)
`, raw, project], { stdio: 'inherit' });
  console.log('icons, splash, start picture and preview written');
})();
