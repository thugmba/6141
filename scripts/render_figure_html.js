// Renders a one-figure HTML page (an element with id="fig") to a PNG.
// Usage: node scripts/render_figure_html.js slides_src/fig_05_02_pdca.html assets/session_05_02_fig_pdca.png
const path = require('path');
const { pathToFileURL } = require('url');
const { chromium } = require('playwright');

const [source, target] = process.argv.slice(2);
if (!source || !target) throw new Error('Usage: node scripts/render_figure_html.js <page.html> <figure.png>');
const root = path.resolve(__dirname, '..');

(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ deviceScaleFactor: 1.5 });
  await page.goto(pathToFileURL(path.resolve(root, source)).href, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.locator('#fig').screenshot({ path: path.resolve(root, target) });
  await browser.close();
  console.log(`Rendered ${target}`);
})();
