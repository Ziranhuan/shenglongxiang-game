/* Record the current standalone pleating game with real pointer input.
 * Requires Playwright and Edge. Serve the repository, then run this script.
 * Frames and capture metadata stay local in .capture-pleating-gallery/.
 */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');
const out = path.resolve('.capture-pleating-gallery');
const base = process.env.PLEATING_TEST_URL || 'http://127.0.0.1:58323';
fs.mkdirSync(out, { recursive: true });

(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: process.env.EDGE_PATH || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' });
  try {
    const page = await browser.newPage({ viewport: { width: 1280, height: 1050 }, deviceScaleFactor: 1 });
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(`${base}/${encodeURIComponent('收褶试玩-视觉重做.html')}`);
    await page.waitForFunction(() => window.demoMinigame?.getState().layout?.ringR);
    await page.evaluate(() => demoMinigame.setMuted(true));
    const game = page.locator('.slx-pleat');
    const clip = await game.boundingBox();
    const box = await game.locator('canvas').boundingBox();
    const layout = await page.evaluate(() => demoMinigame.getState().layout);
    let recording = true;
    const frames = [];
    const started = Date.now();
    const capture = (async () => {
      while (recording) {
        const file = `frame-${String(frames.length).padStart(4, '0')}.png`;
        const at = (Date.now() - started) / 1000;
        await page.screenshot({ path: path.join(out, file), clip });
        frames.push({ file, at });
        await page.waitForTimeout(70);
      }
    })();
    await page.waitForTimeout(800);
    await page.locator('[data-action=fill]').click();
    await page.waitForTimeout(900);
    const start = -Math.PI / 2;
    const point = angle => ({ x: box.x + layout.cx + Math.cos(angle) * layout.ringR, y: box.y + layout.cy + Math.sin(angle) * layout.ringR });
    let p = point(start);
    await page.mouse.move(p.x, p.y);
    await page.mouse.down();
    for (let i = 1; i <= 132; i++) {
      p = point(start + (Math.PI * 2 + 0.006) * i / 132);
      await page.mouse.move(p.x, p.y);
      await page.waitForTimeout(34);
      if (i === 66) {
        await page.mouse.up();
        await page.waitForTimeout(400);
        await game.screenshot({ path: path.join(out, 'pleating-poster.png') });
        await page.mouse.down();
      }
    }
    await page.mouse.up();
    const folded = await page.evaluate(() => demoMinigame.getState());
    assert.equal(folded.metrics.pleatMissingCount, 0);
    assert.equal(folded.pleatClosed.filter(Boolean).length, 22);
    await page.waitForTimeout(650);
    await page.mouse.move(box.x + layout.cx, box.y + layout.cy);
    await page.mouse.down();
    await page.waitForTimeout(550);
    await page.mouse.up();
    await page.waitForFunction(() => window.__lastCraftResult);
    await page.waitForTimeout(1200);
    recording = false;
    await capture;
    const result = await page.evaluate(() => window.__lastCraftResult);
    assert.equal(result.quality, '惊艳');
    assert.equal(result.metrics.seal, 1);
    assert.equal(result.metrics.pleatMissingCount, 0);
    assert.deepEqual(errors, []);
    fs.writeFileSync(path.join(out, 'capture.json'), JSON.stringify({ clip, frames, result, errors }, null, 2));
    console.log(JSON.stringify({ frames: frames.length, seconds: frames.at(-1).at, clip, quality: result.quality, pleats: 22, seal: result.metrics.seal, errors }));
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
