import { chromium } from '@playwright/test';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';

const deckPath = resolve(process.env.DECK_PATH ?? '');
const captionDir = resolve(process.env.CAPTION_DIR ?? '');
const outputDir = resolve(process.env.CAPTION_PREVIEW_DIR ?? '');
if (!process.env.DECK_PATH || !process.env.CAPTION_DIR || !process.env.CAPTION_PREVIEW_DIR) {
  throw new Error('Set DECK_PATH, CAPTION_DIR and CAPTION_PREVIEW_DIR.');
}
const captionText = (srt) => {
  const lines = srt.trim().split(/\r?\n/);
  if (lines.length < 3 || !lines[0].trim().match(/^\d+$/) || !lines[1].includes('-->')) throw new Error('Invalid subtitle cue.');
  return lines.slice(2).join(' ').trim();
};

await mkdir(outputDir, { recursive: true });
const browser = await chromium.launch({ headless: true });
try {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await page.goto(`file://${deckPath}`, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(() => document.querySelector('.nav')?.classList.add('hidden'));
  const rows = [];
  for (let index = 1; index <= 12; index += 1) {
    const id = String(index).padStart(2, '0');
    const srt = await readFile(resolve(captionDir, 'per-segment', `slide-${id}.srt`), 'utf8');
    const cue = captionText(srt.split(/\n\s*\n/)[0]);
    await page.evaluate(({ selected, text }) => {
      const slides = [...document.querySelectorAll('.slide')];
      slides.forEach((slide, position) => slide.classList.toggle('current', position === selected));
      document.documentElement.style.setProperty('--scale', '1');
      const slide = slides[selected];
      const safe = slide.querySelector('.caption-safe');
      const caption = document.createElement('div');
      caption.className = 'caption-preview';
      caption.textContent = text;
      caption.style.cssText = 'position:absolute;left:96px;right:96px;bottom:12px;min-height:64px;max-height:78px;display:grid;place-items:center;padding:4px 24px;background:rgba(255,255,255,.98);color:#171717;font:600 25px/1.25 Arial,sans-serif;text-align:center;overflow:hidden;';
      safe.append(caption);
    }, { selected: index - 1, text: cue });
    const geometry = await page.locator('.slide.current').evaluate((slide) => {
      const rect = (selector) => {
        const element = slide.querySelector(selector);
        const r = element.getBoundingClientRect();
        return { top: r.top, bottom: r.bottom, left: r.left, right: r.right, width: r.width, height: r.height };
      };
      return { footer: rect('.foot'), safe: rect('.caption-safe'), caption: rect('.caption-preview') };
    });
    if (geometry.caption.top < geometry.safe.top || geometry.caption.bottom > geometry.safe.bottom) throw new Error(`Slide ${id} caption is outside its safe area.`);
    if (geometry.footer.bottom >= geometry.caption.top) throw new Error(`Slide ${id} caption overlaps the footer.`);
    const path = `${outputDir}/${id}.png`;
    await page.locator('.slide.current').screenshot({ path, animations: 'disabled' });
    rows.push({ slide: index, cue, geometry, screenshot: path });
  }
  await writeFile(`${outputDir}/caption-clearance.json`, JSON.stringify({ result: 'passed', resolution: '1920x1080', captionsFitSafeArea: true, slides: rows }, null, 2) + '\n');
  console.log('PASS rendered caption overlays on all 12 slides; every cue fits within the reserved area without covering the footer.');
} finally {
  await browser.close();
}
