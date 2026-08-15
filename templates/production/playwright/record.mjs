import { openRecordingBrowser, exactRequest } from '../../../src/browser/live.js';
import { requireGate } from '../../../src/evidence/gates.js';

const baseUrl = process.env.DEMO_URL || 'http://127.0.0.1:3000';
const { browser, context, page } = await openRecordingBrowser({ videoDir: process.env.OUTPUT_DIR || 'output/raw' });
try {
  await page.goto(baseUrl, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('[data-demo-ready="true"]');
  // Replace this block with application-specific visible interactions and
  // evidence gates. Keep every state transition observable in the browser.
  const request = await exactRequest(page, `${baseUrl}/api/requests`, item => item.status === 200);
  requireGate(Boolean(request.trace_id), 'exact trace is available', request);
} finally {
  await page.close();
  await context.close();
  await browser.close();
}
