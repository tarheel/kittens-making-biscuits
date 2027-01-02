// Draws the app's icon and the picture it starts with from Pompom in the game itself, and puts them in ios/.
// Needs Playwright: npm install --no-save playwright
import { mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const { chromium } = createRequire(import.meta.url)('playwright');
const root = fileURLToPath(new URL('..', import.meta.url)), assets = root + 'ios/App/App/Assets.xcassets/';
const browser = await chromium.launch();
const page = await browser.newPage();
await page.goto('file://' + root + 'index.html');
const { cat, style } = await page.evaluate(() => ({
  cat: document.getElementById('cat0').outerHTML, style: document.querySelector('style').textContent,
}));
/** Pompom, `size` pixels square, showing `box` of the drawing, on `background`. */
async function draw(path, size, box, background, tail = true) {
  await page.setViewportSize({ width: size, height: size });
  await page.setContent(`<style>${style}body{background:${background}}svg{display:block}*{animation:none!important}</style>
    <svg width="${size}" height="${size}" viewBox="${box}">${cat}</svg>`);
  // The tail: the curve, its stripes and its tip.
  if (!tail) await page.evaluate(() => document.querySelectorAll('path[d^="M26 42"],path[d^="M36 36l6"],circle[cx="50"][cy="12"]').forEach((e) => e.remove()));
  await page.screenshot({ path, omitBackground: background == 'none' });
}
mkdirSync(assets + 'Launch.imageset', { recursive: true });
await draw(assets + 'AppIcon.appiconset/AppIcon.png', 1024, '-51 -66 102 102', '#93d8d0', false);
for (const n of [1, 2, 3]) await draw(assets + `Launch.imageset/Launch@${n}x.png`, 200 * n, '-68 -70 136 136', 'none');
await browser.close();
