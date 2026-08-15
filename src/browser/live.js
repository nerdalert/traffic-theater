import { chromium } from '@playwright/test';

export async function openRecordingBrowser({ width = 1920, height = 1080, videoDir }) {
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({ viewport: { width, height }, recordVideo: videoDir ? { dir: videoDir, size: { width, height } } : undefined });
  return { browser, context, page: await context.newPage() };
}

export async function waitForJob(page, endpoint, { previousId = null, timeoutMs = 120000 } = {}) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    const response = await page.evaluate(async url => (await fetch(url)).json(), endpoint);
    if (response.job && response.job.id !== previousId && !response.job.running) return response.job;
    await page.waitForTimeout(500);
  }
  throw new Error(`timed out waiting for ${endpoint}`);
}

export async function exactRequest(page, endpoint, predicate, { timeoutMs = 30000 } = {}) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    const response = await page.evaluate(async url => (await fetch(url)).json(), endpoint);
    const match = (response.items || []).find(predicate);
    if (match) return match;
    await page.waitForTimeout(1000);
  }
  throw new Error(`exact request was not indexed at ${endpoint}`);
}
