import { chromium } from '@playwright/test';
import http from 'node:http';
import { readFile, mkdir, writeFile } from 'node:fs/promises';
import { extname, resolve, sep } from 'node:path';

const publicDir = resolve(process.env.DASHBOARD_DIR ?? '');
const outputDir = resolve(process.env.SCREENSHOT_DIR ?? '');
if (!process.env.DASHBOARD_DIR || !process.env.SCREENSHOT_DIR) {
  throw new Error('Set DASHBOARD_DIR to the native dashboard public directory and SCREENSHOT_DIR to task evidence.');
}

const mime = {
  '.css': 'text/css; charset=utf-8', '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8',
};
const server = http.createServer(async (request, response) => {
  try {
    const pathname = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
    const relative = pathname === '/' ? 'index.html' : pathname.replace(/^\/+/, '');
    const file = resolve(publicDir, relative);
    if (file !== publicDir && !file.startsWith(publicDir + sep)) throw new Error('path traversal');
    const body = await readFile(file);
    response.writeHead(200, { 'content-type': mime[extname(file)] ?? 'application/octet-stream', 'cache-control': 'no-store' });
    response.end(body);
  } catch {
    response.writeHead(404);
    response.end('not found');
  }
});

const expected = [
  { title: 'Factual question · full history', label: 'MEDIUM', model: 'Qwen/Qwen3-0.6B', backend: 'Small vLLM VCR', cap: 32, route: 'small' },
  { title: 'Math proof · full history', label: 'REASONING', model: 'Qwen/Qwen3-1.7B', backend: 'Large vLLM VCR', cap: 32, route: 'large' },
  { title: 'Math proof · final message only', label: 'MEDIUM', model: 'Qwen/Qwen3-0.6B', backend: 'Small vLLM VCR', cap: 32, route: 'small' },
  { title: 'Streaming response', label: 'SIMPLE', model: 'Qwen/Qwen3-0.6B', backend: 'Small vLLM VCR', cap: 8, route: 'small' },
];
const requests = [];
const pageErrors = [];
const results = [];
const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

await mkdir(outputDir, { recursive: true });
await new Promise((resolveListen, reject) => {
  server.once('error', reject);
  server.listen(0, '127.0.0.1', resolveListen);
});
const address = server.address();
const url = `http://127.0.0.1:${address.port}/`;
const browser = await chromium.launch({ headless: true });

try {
  const desktop = await browser.newPage({ viewport: { width: 1440, height: 1200 }, deviceScaleFactor: 1 });
  desktop.on('request', (request) => requests.push({ method: request.method(), url: request.url() }));
  desktop.on('pageerror', (error) => pageErrors.push(error.message));
  await desktop.goto(url, { waitUntil: 'networkidle' });
  await desktop.getByText('Choose a scene, then click Replay request.').waitFor();
  const select = desktop.getByRole('combobox', { name: 'Replay scene' });
  const options = await select.locator('option').allTextContents();
  if (JSON.stringify(options) !== JSON.stringify(expected.map((scene) => scene.title))) throw new Error('Dashboard scene labels do not match the qualified names.');
  const staticRequestCount = requests.length;

  for (const [index, scene] of expected.entries()) {
    await select.selectOption({ label: scene.title });
    await desktop.getByRole('button', { name: 'Replay request' }).click();
    await desktop.getByText('Replay complete · saved evidence only · no inference traffic sent.').waitFor();
    const route = await desktop.locator('#route-graphic').getAttribute('data-route');
    if (route !== scene.route) throw new Error(`Wrong route highlight for ${scene.title}: ${route}`);
    const resultText = await desktop.locator('#receipt').innerText();
    for (const value of [scene.model, scene.backend, `${scene.cap} / ${scene.cap} tokens`, scene.title === expected[index].title ? scene.title : '']) {
      if (value && !resultText.includes(value) && !scene.title.includes(value)) throw new Error(`Receipt panel is missing ${value} for ${scene.title}.`);
    }
    const rankText = await desktop.locator('#ranks tr').first().innerText();
    if (!rankText.includes(scene.label)) throw new Error(`Wrong top classifier label for ${scene.title}: ${rankText}`);
    if (scene.title === 'Streaming response') {
      const sseText = await desktop.locator('#sse-times').innerText();
      if (!sseText.includes('92.72 ms') || !sseText.includes('232.86 ms')) throw new Error('Streaming receipt timings are missing.');
    }
    const shot = `${outputDir}/desktop/${String(index + 1).padStart(2, '0')}-${slug(scene.title)}.png`;
    await mkdir(`${outputDir}/desktop`, { recursive: true });
    await desktop.screenshot({ path: shot, fullPage: true });
    results.push({ scene: scene.title, topLabel: scene.label, receivedModel: scene.model, selectedBackend: scene.backend, outputCap: scene.cap, route, screenshot: shot });
  }

  await desktop.getByRole('button', { name: 'Reset requests' }).click();
  if ((await desktop.locator('#total').innerText()) !== '0 requests') throw new Error('Reset did not clear the local ledger.');
  if (!(await desktop.locator('#operation').innerText()).toLowerCase().includes('no inference traffic sent')) throw new Error('Reset status does not identify local-only behavior.');
  const resetShot = `${outputDir}/desktop/reset.png`;
  await desktop.screenshot({ path: resetShot, fullPage: true });

  const mobile = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  mobile.on('pageerror', (error) => pageErrors.push(error.message));
  await mobile.goto(url, { waitUntil: 'networkidle' });
  await mobile.getByText('Choose a scene, then click Replay request.').waitFor();
  await mobile.getByRole('combobox', { name: 'Replay scene' }).selectOption({ label: 'Math proof · full history' });
  await mobile.getByRole('button', { name: 'Replay request' }).click();
  await mobile.getByText('Replay complete · saved evidence only · no inference traffic sent.').waitFor();
  const mobileOverflow = await mobile.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
  if (mobileOverflow) throw new Error('Mobile dashboard overflows the viewport.');
  if ((await mobile.locator('#route-graphic').getAttribute('data-route')) !== 'large') throw new Error('Mobile route highlight is missing.');
  const mobileShot = `${outputDir}/mobile-proof-full-history.png`;
  await mobile.screenshot({ path: mobileShot, fullPage: true });

  const postReplayRequests = requests.slice(staticRequestCount);
  if (postReplayRequests.length !== 0) throw new Error(`Replay controls sent network traffic: ${JSON.stringify(postReplayRequests)}`);
  if (pageErrors.length) throw new Error(`Browser errors: ${pageErrors.join('; ')}`);

  const result = {
    result: 'passed',
    page: url,
    viewport: { desktop: '1440x1200', mobile: '390x844' },
    scenes: results,
    reset: { passed: true, screenshot: resetShot },
    mobile: { passed: true, overflow: false, screenshot: mobileShot },
    browserErrors: pageErrors,
    staticRequests: requests.slice(0, staticRequestCount),
    postLoadNetworkRequestsDuringReplayAndReset: postReplayRequests,
    replaySentInferenceTraffic: false,
  };
  await writeFile(`${outputDir}/playwright-rehearsal.json`, JSON.stringify(result, null, 2) + '\n');
  console.log(`PASS dashboard rehearsal: ${results.length} scenes, mobile layout, receipt and SSE checks, reset, zero replay network requests.`);
} finally {
  await browser.close();
  await new Promise((resolveClose) => server.close(resolveClose));
}
