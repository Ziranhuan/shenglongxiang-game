const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const { chromium } = require('playwright');
let base = process.env.CHAPTER_TEST_URL;
const out = path.resolve('.impeccable/review-chapter2');
fs.mkdirSync(out, { recursive: true });
const chapter = JSON.parse(fs.readFileSync('docs/data/chapter2.json', 'utf8'));
const nodeIds = new Set(Object.keys(chapter.nodes));
for (const [id, node] of Object.entries(chapter.nodes)) {
  const targets = [node.next, node.success_next, node.fail_next,
    ...Object.values(node.quality_routes || {}).map(route => route.next),
    ...(node.options || []).map(option => option.next)];
  for (const target of targets.filter(Boolean)) assert(nodeIds.has(target), `${id} -> ${target}`);
  for (const asset of [node.bg_src, node.portrait_src].filter(Boolean)) assert(fs.existsSync(path.join('docs', asset)), asset);
}

(async () => {
  const server = base ? null : http.createServer((req, res) => {
    const target = path.resolve('.' + decodeURIComponent(req.url.split('?')[0]));
    const file = fs.existsSync(target) && fs.statSync(target).isDirectory() ? path.join(target, 'index.html') : target;
    if (!file.startsWith(path.resolve('.') + path.sep) || !fs.existsSync(file)) { res.writeHead(404).end(); return; }
    res.setHeader('Content-Type', ({ '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html', '.json': 'application/json', '.webp': 'image/webp' })[path.extname(file)] || 'application/octet-stream');
    fs.createReadStream(file).pipe(res);
  });
  if (server) { await new Promise(resolve => server.listen(0, '127.0.0.1', resolve)); base = `http://127.0.0.1:${server.address().port}/docs/`; }
  const browser = await chromium.launch({ headless: true, executablePath: process.env.EDGE_PATH || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' });
  const errors = [], results = [];
  async function info(page) {
    return page.evaluate(() => ({ state: SLXChapter.getState(), node: SLXChapter.getCurrentNode() }));
  }
  async function click(page, selector) { await page.locator(selector).click(); }
  async function saveShot(page, name) {
    await page.locator('#play').scrollIntoViewIfNeeded();
    const overlay = page.locator('.stage-overlay:not(.hidden)');
    await overlay.evaluate(element => { element.scrollTop = 0; });
    const bounds = await overlay.boundingBox();
    const content = await overlay.locator(':scope > div').boundingBox();
    assert(content.y >= bounds.y, `overlay heading clipped: ${name}`);
    for (const size of await page.locator('.c2-host button:visible').evaluateAll(buttons => buttons.map(b => { const r = b.getBoundingClientRect(); return { label: b.textContent.trim(), width: r.width, height: r.height }; }))) {
      assert(size.width >= 48 && size.height >= 48, `touch target ${name}: ${JSON.stringify(size)}`);
    }
    await page.screenshot({ path: path.join(out, name + '.jpg'), type: 'jpeg', quality: 65 });
  }
  async function seed(page, state) {
    await page.evaluate(state => localStorage.setItem('shenglongxiang_ch1_save_v2', JSON.stringify({ state, historyStack: [] })), state);
    await page.reload();
    await click(page, '#btn-play-resume');
  }
  async function advanceLine(page) {
    await page.evaluate(() => { document.getElementById('dialogue-bar').click(); document.getElementById('dialogue-bar').click(); });
  }
  async function playMatch(page, width) {
    let captured = false;
    for (let i = 0; i < 25; i++) {
      const { state, node } = await info(page);
      if (node.type !== 'minigame') return;
      const progress = state.chapter2_progress[state.node];
      if (progress.finished) { assert(await page.locator('.c2-puzzle').count()); await click(page, '.chapter2-actions button'); return; }
      if (!captured) { await saveShot(page, `matching-${width}`); captured = true; }
      if (progress.round === 0 && !progress.misses) {
        const different = progress.cards.findIndex(name => name !== progress.cards[0]);
        await click(page, '[data-card="0"]');
        await click(page, `[data-card="${different}"]`);
        await page.waitForFunction(() => !document.querySelector('.ingredient-card.is-open'));
        assert.equal((await info(page)).state.chapter2_progress[state.node].misses, 1);
      }
      const names = [...new Set(progress.cards)];
      for (const name of names) {
        const current = (await info(page)).state.chapter2_progress[state.node];
        const pair = current.cards.map((item, index) => item === name ? index : -1).filter(index => index >= 0 && !current.matched.includes(index));
        const previousStory = await page.locator('.c2-dialogue').textContent();
        for (let n = 0; n < pair.length; n++) {
          await click(page, `[data-card="${pair[n]}"]`);
          if (n === 0) assert.equal(await page.locator('.c2-dialogue').textContent(), previousStory, 'first flip preserves the previous story');
        }
        assert((await page.locator('.c2-dialogue').textContent()).includes(chapter.ingredients[name]));
      }
      if (progress.round === 0) {
        // Reload after collecting a round: pairs and the shuffled deck survive.
        const before = (await info(page)).state.chapter2_progress[state.node];
        await page.reload();
        await click(page, '#btn-play-resume');
        assert.deepEqual((await info(page)).state.chapter2_progress[state.node], before);
      }
      await click(page, '.chapter2-actions button');
    }
    throw new Error('Matching did not finish');
  }
  async function playRubbing(page, width, touch) {
    await click(page, '.chapter2-actions button');
    const canvas = page.locator('.rubbing-canvas');
    await canvas.scrollIntoViewIfNeeded();
    const rect = await canvas.boundingBox();
    await page.mouse.move(rect.x + rect.width * .1, rect.y + rect.height * .25);
    await page.mouse.down();
    await page.mouse.move(rect.x + rect.width * .75, rect.y + rect.height * .35, { steps: 24 });
    await page.mouse.up();
    const midway = (await info(page)).state.chapter2_progress.z2_hide_game;
    assert(midway.ink.some(Boolean) && midway.ink.some(v => v === 0), 'continuous partial graphite coverage');
    assert(Number(await canvas.getAttribute('data-brush-samples')) > 60, 'high density brush samples');
    await page.reload(); await click(page, '#btn-play-resume');
    assert.deepEqual((await info(page)).state.chapter2_progress.z2_hide_game.ink, midway.ink, 'exact graphite restoration');
    if (width === 960) { await canvas.focus(); await page.keyboard.press('Space'); }
    if (touch) {
      await canvas.scrollIntoViewIfNeeded(); const r = await canvas.boundingBox();
      await page.touchscreen.tap(r.x + r.width * .7, r.y + r.height * .7);
    }
    for (let i = 0; i < 15 && (await info(page)).state.chapter2_progress.z2_hide_game.rubbed.length < 15; i++) await page.getByRole('button', { name: '轻涂一笔', exact: true }).click();
    await page.waitForFunction(() => SLXChapter.getState().chapter2_progress.z2_hide_game.rubbed.length === 15);
    assert.equal((await info(page)).state.chapter2_progress.z2_hide_game.rubbed.length, 15);
    const inscription = await page.locator('.rubbing-canvas').getAttribute('data-inscription');
    assert(chapter.nodes.z2_hide_game.game_config.result_lines['惊艳'].includes(inscription));
    assert(inscription.includes('四十年'));
    const fontSize = Number(await page.locator('.rubbing-canvas').getAttribute('data-font-size'));
    assert(fontSize >= 18, 'rubbing inscription remains readable');
    await saveShot(page, `rubbing-${width}`);
    await page.reload();
    await click(page, '#btn-play-resume');
    assert.equal((await info(page)).state.chapter2_progress.z2_hide_game.rubbed.length, 15);
    await page.getByRole('button', { name: '铅印好了，准备揭纸', exact: true }).click();
    await page.getByRole('button', { name: '揭纸，读外公的字', exact: true }).click();
    await page.locator('.c2-inscription').waitFor();
    assert((await page.locator('.c2-inscription').textContent()).includes(inscription), 'complete inscription is readable and accessible');
    await page.getByRole('button', { name: chapter.nodes.z2_hide_game.game_config.button, exact: true }).click();
  }
  try {
    for (const width of [1280, 960, 390]) {
      const page = await browser.newPage({ viewport: { width, height: width === 390 ? 844 : width === 960 ? 540 : 720 }, hasTouch: width === 390, isMobile: width === 390, reducedMotion: width === 960 ? 'reduce' : 'no-preference' });
      page.on('pageerror', error => errors.push(error.message));
      page.on('response', response => { if (response.status() >= 400 && response.url().startsWith(base)) errors.push(`${response.status()} ${response.url()}`); });
      await page.goto(base);
      await page.waitForFunction(() => SLXChapter.getCurrentNode());
      await saveShot(page, `cover-${width}`);
      await click(page, '#btn-chapter2');
      assert.equal((await info(page)).state.node, 'chapter2_teaser');
      assert.match(await page.locator('#hud-chapter').textContent(), /第二章/);
      const visited = new Set();
      let retried = false;
      for (let i = 0; i < 240; i++) {
        const { state, node } = await info(page);
        visited.add(state.node);
        if (node.type === 'ending') break;
        if (node.type === 'line') await advanceLine(page);
        else if (node.type === 'title_card') await click(page, '#btn-tc-next');
        else if (node.type === 'choice') {
          // Desktop takes the complete old-town detour; mobile takes the direct route.
          const index = width === 390 && state.node === 'z2_extra_choice' ? 1 : 0;
          await page.locator('#choices-list button').nth(index).click();
        } else if (node.type === 'minigame') {
          if (node.gameplay === 'ingredient_match') await playMatch(page, width);
          else await playRubbing(page, width, width === 390);
        } else if (node.type === 'confrontation') {
          await saveShot(page, `confrontation-${width}`);
          if (!retried) {
            const wrong = node.evidence.findIndex(item => ![node.correct_evidence, ...(node.acceptable_evidence || [])].includes(item.id));
            for (let n = 0; n < 3; n++) {
              await click(page, `[data-evidence="${wrong}"]`);
              assert.equal((await info(page)).state.node, state.node, 'preview never submits');
              await click(page, '[data-present]');
              if (n === 0) {
                await page.reload(); await click(page, '#btn-play-resume');
                assert.equal((await info(page)).state.confrontation_misses[state.node], 1);
                assert.equal(await page.locator('.is-tried').count(), 1);
              }
            }
            assert.equal((await info(page)).state.node, node.fail_next);
            await advanceLine(page);
            assert.equal((await info(page)).state.node, state.node);
            retried = true;
          }
          const accepted = width === 390 && node.acceptable_evidence ? node.acceptable_evidence[1] : node.correct_evidence;
          await click(page, `[data-evidence="${node.evidence.findIndex(item => item.id === accepted)}"]`);
          if (width === 960) await page.keyboard.press('Enter');
          else await click(page, '[data-present]');
          await page.waitForFunction(id => SLXChapter.getState().node !== id, state.node);
        } else throw new Error(`Unhandled ${state.node}: ${node.type}`);
        assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `overflow ${width} ${state.node}`);
      }
      const { state, node } = await info(page);
      assert.equal(node.type, 'ending');
      for (const id of ['z2_2B_game', 'z2_2E_round1', 'z2_2E_round2', 'z2_2E_round3', 'z2_hide_game', 'z2_end_card']) assert(visited.has(id), id);
      assert(state.flags.includes('心灵对质通关'));
      assert(state.flags.includes('第二章完成'));
      assert(state.recipes.includes('第二褶·掌心'));
      assert.equal(state.minigame_results.chapter2_food_match, '合格');
      assert.equal(state.minigame_results.chapter2_steamer_rubbing, '惊艳');
      await saveShot(page, `ending-${width}`);
      // Returning to chapter selection retains the completed save.
      await click(page, '#btn-chapter-cover');
      await click(page, '#btn-play-resume');
      assert.equal((await info(page)).node.type, 'ending');
      // A legacy Chapter 1 ending continues with all five material states intact.
      const materials = { knead: { version: 2, hydration: .55 } };
      await seed(page, { node: 'q018__action', craft_metrics: materials, flags: ['第一章收工'] });
      await click(page, '#btn-next-chapter');
      assert.equal((await info(page)).state.node, 'chapter2_teaser');
      assert.deepEqual((await info(page)).state.craft_metrics.knead, materials.knead);
      // First chapter and the express kitchen remain accessible.
      await click(page, '#btn-restart');
      await click(page, '#btn-play-start');
      assert.equal((await info(page)).state.node, 'c001');
      await click(page, '#btn-restart');
      await click(page, '#btn-express-cook');
      await page.waitForFunction(() => SLXMiniGames.getActiveState()?.step === 'knead');
      await click(page, '#btn-restart');
      results.push({ width, visited: [...visited], wrongEvidenceRetry: retried, persisted: true });
      await page.close();
    }
    assert.deepEqual(errors, []);
    fs.writeFileSync(path.join(out, 'results.json'), JSON.stringify({ passed: true, results, errors }, null, 2));
    console.log(JSON.stringify({ passed: true, routes: results.map(row => ({ width: row.width, nodes: row.visited.length })), errors }));
  } finally { await browser.close(); server?.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
