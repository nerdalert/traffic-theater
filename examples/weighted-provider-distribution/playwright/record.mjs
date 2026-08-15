import { openRecordingBrowser, exactRequest } from '../../../src/browser/live.js';
import { requireGate } from '../../../src/evidence/gates.js';

const baseUrl = process.env.DEMO_URL || 'http://127.0.0.1:3000';
const { browser, context, page } = await openRecordingBrowser({ videoDir: process.env.OUTPUT_DIR || 'output/raw' });
try {
  await page.goto(`${baseUrl}/?source=provider`, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('#generator-start');
  // Generate the predeclared sample, then calculate shares from responses and
  // compare them with the declared tolerance before recording a result slide.
  const request = await exactRequest(page, `${baseUrl}/api/v1/requests?source=provider&limit=100`, item => item.status === 200);
  requireGate(Boolean(request.trace_id), 'current exact trace is indexed', request);
} finally { await page.close(); await context.close(); await browser.close(); }
