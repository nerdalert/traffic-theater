import assert from 'node:assert/strict';
import { chromium } from '@playwright/test';

const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  const errors = [];
  page.on('pageerror', (error) => errors.push(error.message));
  await page.goto(process.env.DEMO_URL || 'http://127.0.0.1:4183');
  await page.getByText('Recorded Kind replay').waitFor();
  const scenes = [
    ['Fact lookup · FULL', 'Qwen/Qwen3-0.6B', 'MEDIUM'],
    ['Proof · FULL', 'Qwen/Qwen3-1.7B', 'REASONING'],
    ['Proof · latest turn', 'Qwen/Qwen3-0.6B', 'MEDIUM'],
    ['Streaming proof', 'Qwen/Qwen3-0.6B', 'SIMPLE'],
  ];
  await page.getByRole('button', { name: /Replay request/ }).waitFor({ state: 'visible' });
  assert.match(await page.locator('#ranks').textContent(), /No classification yet/);
  let count = 0;
  for (const [name, model, rank] of scenes) {
    await page.getByLabel('Conversation', { exact: true }).selectOption({ label: name });
    await page.getByRole('button', { name: /Replay request/ }).click();
    await page.waitForFunction(() => document.getElementById('operation').textContent === 'Replay complete');
    count += 1;
    assert.equal(await page.locator('#ledger tr').count(), count);
    assert.equal(await page.locator('#backend').textContent(), model);
    const branch = model.endsWith('0.6B') ? 'small' : 'large';
    assert.equal(await page.locator('#route-graphic').getAttribute('data-route'), branch);
    assert.equal(await page.locator(`.route-edge.${branch}`).evaluate((path) => getComputedStyle(path).stroke), 'rgb(176, 0, 0)');
    assert.ok((await page.locator('#pools article.selected').textContent()).includes(model));
    assert.equal(await page.locator('#ranks .rank-meter').count(), 4);
    assert.equal(await page.locator('#ranks tr').first().locator('td').nth(1).textContent(), rank);
    assert.match(await page.locator('#receipt').textContent(), /\/v1\/chat\/completions/);
  }
  const timings = await page.locator('#receipt dd').allTextContents();
  assert.ok(Number.parseFloat(timings.at(-2)) < Number.parseFloat(timings.at(-1)));
  for (const width of [1440, 760, 390]) {
    await page.setViewportSize({ width, height: 900 });
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  }
  await page.getByRole('button', { name: 'Reset requests' }).click();
  assert.equal(await page.locator('#total').textContent(), '0 requests');
  assert.equal(await page.locator('#route-graphic').getAttribute('data-route'), null);
  assert.match(await page.locator('#ranks').textContent(), /No classification yet/);
  assert.deepEqual(errors, []);
  console.log('Four replay scenes, receipt, SSE timing, and responsive layout verified.');
} finally {
  await browser.close();
}
