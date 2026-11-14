import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import { openRecordingBrowser } from '../../../src/browser/live.js';

const baseUrl = process.env.DEMO_URL || 'http://127.0.0.1:4177';
const outputDir = process.env.OUTPUT_DIR || 'output/grid-dynamo-signals';
await fs.mkdir(outputDir, { recursive: true });
const { browser, context, page } = await openRecordingBrowser({ videoDir: outputDir });
try {
  await page.goto(baseUrl, { waitUntil: 'domcontentloaded' });
  for (const id of ['pool-pool-a', 'pool-pool-b', 'pool-site-pool']) {
    await page.waitForSelector(`[data-testid="${id}"]`, { timeout: 30000 });
  }
  await page.waitForSelector('[data-testid="candidate-pool-a"]', { timeout: 30000 });
  await page.waitForSelector('[data-testid="candidate-pool-b"]', { timeout: 30000 });
  await page.waitForSelector('[data-testid="site-candidate-site-pool"]', { timeout: 30000 });
  const hubCandidates = await page.locator('[data-testid^="candidate-pool-"]').count();
  const siteCandidates = await page.locator('[data-testid^="site-candidate-"]').count();
  assert.equal(hubCandidates, 2, 'Hub overlay should contain only Pool A and Pool B');
  assert.equal(siteCandidates, 3, 'Site Gateway snapshot should contain all three pools');
  await page.screenshot({ path: path.join(outputDir, 'baseline.png'), fullPage: true });
  console.log(`PASS: three pool cards; Hub candidates=${hubCandidates}; Site Gateway candidates=${siteCandidates}`);
  console.log('Read-only check: no pressure or traffic actions were started.');
} finally {
  await page.close();
  await context.close();
  await browser.close();
}
