const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const base = process.env.PLEATING_TEST_URL || 'http://127.0.0.1:58323';
(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: process.env.EDGE_PATH || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' });
  try {
    for (const width of [1280, 390]) {
      const page = await browser.newPage({ viewport: { width, height: 1000 } });
      await page.goto(`${base}/docs/`);
      const gallery = page.locator('#gallery');
      await gallery.scrollIntoViewIfNeeded();
      assert.equal(await gallery.locator('figure').count(), 6);
      assert.equal(await gallery.locator('[src*="wrapper-"], [srcset*="wrapper-"], .gallery-shot-wrapper').count(), 0);
      const [grandpa, filling, pleating] = await Promise.all([
        gallery.locator('.gallery-shot-lead').boundingBox(),
        gallery.locator('figure').nth(1).boundingBox(),
        gallery.locator('.gallery-shot-pleating').boundingBox(),
      ]);
      if (width > 900) {
        assert(grandpa.x < filling.x && grandpa.x < pleating.x);
        assert.equal(filling.x, pleating.x);
        assert(filling.y + filling.height <= pleating.y);
        assert.equal(await gallery.locator('.gallery-shot-lead').evaluate(element => getComputedStyle(element).gridRow), '1 / span 2');
      } else {
        assert(grandpa.y + grandpa.height <= filling.y);
        assert(filling.y + filling.height <= pleating.y);
      }
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      console.log(`${width}px: original six-image layout restored; wrapper preview absent`);
      await page.close();
    }
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
