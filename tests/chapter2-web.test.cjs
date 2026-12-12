const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');
const base = process.env.CHAPTER_TEST_URL || 'http://127.0.0.1:58323/docs/';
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
      if (progress.finished) { await click(page, '.chapter2-actions button'); return; }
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
        const pair = progress.cards.map((item, index) => item === name ? index : -1).filter(index => index >= 0 && !progress.matched.includes(index));
        for (const index of pair) await click(page, `[data-card="${index}"]`);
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
    if (touch) {
      const rect = await page.locator('.rubbing-canvas').boundingBox();
      for (let y = 0; y < 3; y++) for (let x = 0; x < 5; x++) {
        await page.touchscreen.tap(rect.x + rect.width * (x + .5) / 5, rect.y + rect.height * (y + .5) / 3);
      }
    } else {
      for (let i = 0; i < 15; i++) await page.getByRole('button', { name: '轻涂一笔', exact: true }).click();
    }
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
    await click(page, '.chapter2-actions button');
    await click(page, '.chapter2-actions button');
  }
  try {
    for (const width of [1280, 390]) {
      const page = await browser.newPage({ viewport: { width, height: 950 }, hasTouch: width === 390, isMobile: width === 390 });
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
            for (let n = 0; n < 3; n++) await click(page, `[data-evidence="${wrong}"]`);
            assert.equal((await info(page)).state.node, node.fail_next);
            await advanceLine(page);
            assert.equal((await info(page)).state.node, state.node);
            retried = true;
          }
          const accepted = width === 390 && node.acceptable_evidence ? node.acceptable_evidence[1] : node.correct_evidence;
          await click(page, `[data-evidence="${node.evidence.findIndex(item => item.id === accepted)}"]`);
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
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
