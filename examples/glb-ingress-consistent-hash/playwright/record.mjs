import { openRecordingBrowser, exactRequest } from '../../../src/browser/live.js';
import { requireGate } from '../../../src/evidence/gates.js';

const baseUrl = process.env.DEMO_URL || 'http://127.0.0.1:3001';
const { browser, context, page } = await openRecordingBrowser({ videoDir: process.env.OUTPUT_DIR || 'output/raw' });
try {
  await page.goto(`${baseUrl}/?source=glb`, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('#glb-ingress-state-body');
  const state = await page.locator('#glb-ingress-state-body').innerText();
  requireGate(state.includes('X-Edge-Session-Id'), 'hash key is visible', { state });
  // The application-specific withdrawal and recovery actions belong here.
  // Keep them visible in the browser and gate each phase with current evidence.
  const request = await exactRequest(page, `${baseUrl}/api/v1/requests?source=glb&limit=100`, item => item.status === 200);
  requireGate(Boolean(request.trace_id), 'current exact trace is indexed', request);
} finally { await page.close(); await context.close(); await browser.close(); }
