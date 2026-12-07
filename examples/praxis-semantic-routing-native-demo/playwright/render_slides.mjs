import { chromium } from '@playwright/test';
import { mkdir, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';

const deckPath = resolve(process.env.DECK_PATH ?? '');
const outputDir = resolve(process.env.RENDER_DIR ?? '');
const pdfPath = resolve(process.env.PDF_PATH ?? '');
if (!process.env.DECK_PATH || !process.env.RENDER_DIR || !process.env.PDF_PATH) {
  throw new Error('Set DECK_PATH, RENDER_DIR and PDF_PATH before rendering.');
}

await mkdir(outputDir, { recursive: true });
const browser = await chromium.launch({ headless: true });
try {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', (error) => errors.push(error.message));
  await page.goto(`file://${deckPath}`, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(() => document.querySelector('.nav')?.classList.add('hidden'));
  const slides = page.locator('.slide');
  const count = await slides.count();
  if (count !== 12) throw new Error(`Expected 12 slides; found ${count}.`);
  const reports = [];
  for (let index = 0; index < count; index += 1) {
    await page.evaluate((selected) => {
      document.querySelectorAll('.slide').forEach((slide, position) => slide.classList.toggle('current', position === selected));
      document.documentElement.style.setProperty('--scale', '1');
    }, index);
    const slide = slides.nth(index);
    await slide.waitFor({ state: 'visible' });
    const layout = await slide.evaluate((node) => {
      const rect = (selector) => {
        const r = node.querySelector(selector)?.getBoundingClientRect();
        return r ? { top: r.top, right: r.right, bottom: r.bottom, left: r.left, width: r.width, height: r.height } : null;
      };
      const clipping = [...node.querySelectorAll('.content, h1, .panel, .foot')]
        .filter((element) => element.scrollHeight > element.clientHeight + 2 || element.scrollWidth > element.clientWidth + 2)
        .map((element) => ({ selector: element.className || element.tagName.toLowerCase(), scrollWidth: element.scrollWidth, clientWidth: element.clientWidth, scrollHeight: element.scrollHeight, clientHeight: element.clientHeight }));
      return {
        label: node.getAttribute('aria-label'),
        width: node.getBoundingClientRect().width,
        height: node.getBoundingClientRect().height,
        content: rect('.content'),
        footer: rect('.foot'),
        captionSafe: rect('.caption-safe'),
        clipping,
      };
    });
    if (Math.round(layout.width) !== 1920 || Math.round(layout.height) !== 1080) throw new Error(`Slide ${index + 1} is not 1920×1080: ${layout.width}×${layout.height}`);
    if (layout.footer.bottom > layout.captionSafe.top + 1) throw new Error(`Slide ${index + 1} footer overlaps the caption-safe area.`);
    if (layout.clipping.length) throw new Error(`Slide ${index + 1} contains clipped content: ${JSON.stringify(layout.clipping)}`);
    const filename = `${String(index + 1).padStart(2, '0')}.png`;
    await slide.screenshot({ path: `${outputDir}/${filename}`, animations: 'disabled' });
    reports.push({ slide: index + 1, ...layout, screenshot: filename });
  }
  await page.emulateMedia({ media: 'print' });
  await page.pdf({ path: pdfPath, width: '20in', height: '11.25in', printBackground: true, displayHeaderFooter: false, preferCSSPageSize: true });
  if (errors.length) throw new Error(`Slide deck browser errors: ${errors.join('; ')}`);
  await writeFile(`${outputDir}/render-report.json`, JSON.stringify({ result: 'passed', resolution: '1920x1080', slides: reports }, null, 2) + '\n');
  console.log(`PASS rendered ${count} slides at 1920x1080 and wrote ${pdfPath}`);
} finally {
  await browser.close();
}
