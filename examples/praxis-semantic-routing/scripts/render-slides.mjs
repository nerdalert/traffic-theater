import assert from 'node:assert/strict';
import { mkdir } from 'node:fs/promises';
import { chromium } from '@playwright/test';

const browser = await chromium.launch();
const output = new URL('../generated/slides/', import.meta.url);
await mkdir(output, { recursive: true });
try {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  for (let index = 1; index <= 7; index++) {
    const stem = `slide-${String(index).padStart(2, '0')}`;
    await page.goto(new URL(`../slides/${stem}.html`, import.meta.url).href);
    const slide = page.locator('.slide');
    const size = await slide.boundingBox();
    assert.equal(size.width, 1920);
    assert.equal(size.height, 1080);
    const content = await page.locator('.takeaway').boundingBox();
    assert.ok(content.y + content.height <= 940, `${stem} overlaps caption reserve`);
    await slide.screenshot({ path: new URL(`${stem}.png`, output).pathname });
  }
} finally {
  await browser.close();
}
