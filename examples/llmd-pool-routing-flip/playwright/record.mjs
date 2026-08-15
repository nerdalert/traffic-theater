import { openRecordingBrowser, exactRequest } from '../../../src/browser/live.js';
import { requireGate } from '../../../src/evidence/gates.js';

const baseUrl = process.env.DEMO_URL || 'http://127.0.0.1:3000';
const { browser, context, page } = await openRecordingBrowser({ videoDir: process.env.OUTPUT_DIR || 'output/raw' });
try {
  await page.goto(`${baseUrl}/?source=vcr`, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('#llmd-load');
  // Start the visible direct Pool A pressure control, wait for the real metric
  // and serving-revision barriers, then start post-flip consumer traffic.
  const request = await exactRequest(page, `${baseUrl}/api/v1/requests?source=vcr&limit=100`, item => item.status === 200);
  requireGate(Boolean(request.trace_id), 'current exact post-transition trace is indexed', request);
} finally { await page.close(); await context.close(); await browser.close(); }
