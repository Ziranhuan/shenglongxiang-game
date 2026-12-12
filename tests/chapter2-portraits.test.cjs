const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const chapter = JSON.parse(fs.readFileSync('docs/data/chapter2.json', 'utf8'));
const provenance = JSON.parse(fs.readFileSync('docs/assets/chapter2/provenance.json', 'utf8'));
const base = process.env.CHAPTER_TEST_URL || 'http://127.0.0.1:58323/docs/';
const output = path.resolve('.impeccable/review-chapter2-portrait-fix');
fs.mkdirSync(output, { recursive: true });
const offstage = new Set(['迟迟', '迟迟妈妈']);
const affected = Object.entries(chapter.nodes).filter(([, node]) =>
  offstage.has(node.speaker) || node.portrait === '工程师小满');
const shots = new Set(['z2_005', 'z2_006', 'z2_2E_001', 'z2_2E_r1_002', 'z2_2E_r2_004']);
assert.equal(affected.length, 26);
for (const [id, node] of affected) {
  if (offstage.has(node.speaker)) {
    assert(node.portrait_offstage, `${id}: explicit offstage role`);
    assert(!node.portrait_src && !node.portrait, `${id}: retired portrait removed`);
  } else {
    const source = provenance[path.basename(node.portrait_src)]?.source;
    assert(source?.includes('/林小满'), `${id}: engineer keeps Xiaoman's identity`);
    assert(!node.portrait_src.includes('剪影'), `${id}: no generic male portrait`);
  }
}

(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: process.env.EDGE_PATH || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' });
  const errors = [], results = [];
  async function seed(page, id, finishLine = false) {
    await page.evaluate(({ id, finishLine }) => {
      document.getElementById('btn-restart').click();
      localStorage.setItem('shenglongxiang_ch1_save_v2', JSON.stringify({ state: { node: id }, historyStack: [] }));
      document.getElementById('btn-play-resume').click();
      if (finishLine) document.getElementById('dialogue-bar').click();
    }, { id, finishLine });
  }
  try {
    for (const viewport of [{ width: 1280, height: 900 }, { width: 390, height: 844 }, { width: 844, height: 390 }]) {
      const page = await browser.newPage({ viewport });
      page.on('pageerror', error => errors.push(error.message));
      await page.goto(base, { waitUntil: 'domcontentloaded' });
      await page.waitForFunction(() => SLXChapter.getCurrentNode());
      await page.addStyleTag({ content: '*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}' });
      for (const [id, node] of affected) {
        await seed(page, id, node.type === 'line');
        if (node.type === 'line') {
          assert.equal(await page.locator('#speaker-tag').textContent(), node.speaker);
        }
        if (offstage.has(node.speaker)) {
          assert(await page.locator('#portrait-wrap').isHidden(), `${id}: no wrong face left on stage`);
        } else {
          const image = page.locator('#stage-portrait');
          await image.evaluate(element => element.decode());
          assert.equal(await image.getAttribute('src'), node.portrait_src);
          assert(await page.locator('#portrait-wrap').isVisible());
          const ratio = await image.evaluate(element => {
            const rect = element.getBoundingClientRect();
            return Math.abs(rect.width / rect.height - element.naturalWidth / element.naturalHeight);
          });
          assert(ratio < .01, `${id}: correct portrait aspect ratio`);
        }
        assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
        if (shots.has(id) && viewport.width !== 844) {
          await page.locator('#game-stage').scrollIntoViewIfNeeded();
          await page.locator('#game-stage').screenshot({ path: path.join(output, `${viewport.width}-${id}.jpg`), type: 'jpeg', quality: 65 });
        }
      }
      // A visible Xiaoman must disappear when an offstage speaker starts.
      await seed(page, 'z2_003');
      assert(await page.locator('#portrait-wrap').isVisible());
      await page.evaluate(() => {
        document.getElementById('dialogue-bar').click();
        document.getElementById('dialogue-bar').click();
        document.getElementById('dialogue-bar').click();
        document.getElementById('dialogue-bar').click();
      });
      assert.equal(await page.evaluate(() => SLXChapter.getState().node), 'z2_005');
      assert(await page.locator('#portrait-wrap').isHidden());
      results.push({ viewport, correctedNodes: affected.length });
      await page.close();
    }

    // Slow first request: warm the engineer portrait during the preceding line.
    const page = await browser.newPage();
    const target = chapter.nodes.z2_2E_001.portrait_src;
    let requests = 0;
    await page.route('**/*', async route => {
      if (decodeURI(route.request().url()).endsWith(target)) {
        requests += 1;
        await new Promise(resolve => setTimeout(resolve, 650));
      }
      await route.continue();
    });
    await page.goto(base, { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => SLXChapter.getCurrentNode());
    const response = page.waitForResponse(response => decodeURI(response.url()).endsWith(target));
    await seed(page, 'z2_2E_intro');
    await response;
    assert.equal(await page.evaluate(() => SLXChapter.getState().node), 'z2_2E_intro');
    assert.equal(requests, 1, 'portrait starts loading before the engineer speaks');
    await page.evaluate(() => {
      document.getElementById('dialogue-bar').click();
      document.getElementById('dialogue-bar').click();
    });
    await page.locator('#stage-portrait').evaluate(element => element.decode());
    assert.equal(await page.evaluate(() => SLXChapter.getState().node), 'z2_2E_001');
    assert.equal(requests, 1, 'showing the warmed portrait reuses the image');
    await page.close();

    assert.deepEqual(errors, []);
    fs.writeFileSync(path.join(output, 'results.json'), JSON.stringify({ passed: true, results, errors, slowRequestPreloaded: true }, null, 2));
    console.log(JSON.stringify({ passed: true, results, errors, slowRequestPreloaded: true }));
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
