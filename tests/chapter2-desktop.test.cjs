const assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const readline = require('node:readline');
const { chromium } = require('playwright');
const chapter = JSON.parse(fs.readFileSync('docs/data/chapter2.json', 'utf8'));
const output = path.resolve('.impeccable/review-chapter2');
fs.mkdirSync(output, { recursive: true });
const child = spawn(process.env.PYTHON || 'python', ['-u', 'tests/chapter2-desktop-runner.py'], {
  env: { ...process.env, PYTHONIOENCODING: 'utf-8', WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS: '--remote-debugging-port=58441' },
  stdio: ['pipe', 'pipe', 'pipe'], windowsHide: true,
});
let seq = 0, ready = false, diagnostics = '', browser;
const pending = new Map();
readline.createInterface({ input: child.stdout }).on('line', line => {
  if (!line.startsWith('{')) return;
  const message = JSON.parse(line);
  if (message.ready) ready = true;
  const task = pending.get(message.id);
  if (task) { clearTimeout(task.timer); pending.delete(message.id); message.error ? task.reject(new Error(message.error)) : task.resolve(message.data); }
});
child.stderr.on('data', chunk => { diagnostics += chunk; });
child.on('exit', code => { if (code) console.error('Desktop exited:', code, diagnostics); });
const pause = ms => new Promise(resolve => setTimeout(resolve, ms));
async function until(fn, message, timeout = 40000) {
  const start = Date.now();
  while (Date.now() - start < timeout) { const value = await fn(); if (value) return value; await pause(100); }
  throw new Error(message + '\n' + diagnostics);
}
function rpc(action, args = {}) {
  return new Promise((resolve, reject) => {
    const id = ++seq;
    const timer = setTimeout(() => { pending.delete(id); reject(new Error('Desktop RPC timeout: ' + action)); }, 40000);
    pending.set(id, { resolve, reject, timer }); child.stdin.write(JSON.stringify({ id, action, ...args }) + '\n');
  });
}
async function scene(node) {
  if (browser) { await browser.close(); browser = null; }
  await rpc('goto', { node });
  await until(async () => (await rpc('status')).ready, 'WebView2 never became ready');
  browser = await chromium.connectOverCDP('http://127.0.0.1:58441');
  const page = browser.contexts()[0].pages().find(p => p.url().startsWith('http://127.0.0.1'));
  assert(page, 'real embedded WebView page'); await page.waitForSelector('.chapter2-game');
  page.on('pageerror', error => { diagnostics += '\n' + error.message; });
  return page;
}
async function state() { return rpc('status'); }
async function waitNode(node) { return until(async () => { const s = await state(); return s.node === node ? s : null; }, 'Missing route: ' + node); }
async function snapshot(page, name) {
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'desktop overflow');
  await page.screenshot({ path: path.join(output, name + '.jpg'), type: 'jpeg', quality: 60 });
}
(async () => {
  const passed = [];
  try {
    await until(() => ready, 'Tk desktop never started');
    let page = await scene('z2_2B_game');
    await snapshot(page, 'desktop-match');
    for (let round = 0; round < 3; round++) {
      await until(async () => { const p = (await state()).progress; return p.round === round && p.cards.length > 0; }, 'round snapshot not received');
      const p = (await state()).progress;
      for (const name of chapter.ingredient_rounds[round]) {
        for (const i of p.cards.flatMap((n, i) => n === name ? [i] : [])) await page.locator(`[data-card="${i}"]`).click();
      }
      await until(async () => (await state()).progress.matched.length === p.cards.length, 'pair snapshot not persisted');
      if (round === 0) {
        const before = (await state()).progress;
        await browser.close(); browser = null;
        await rpc('resume');
        await until(async () => (await state()).ready, 'restored WebView not ready');
        browser = await chromium.connectOverCDP('http://127.0.0.1:58441');
        page = browser.contexts()[0].pages().find(p => p.url().startsWith('http://127.0.0.1'));
        await page.waitForSelector('.ingredient-grid');
        assert.deepEqual((await state()).progress, before);
      }
      await page.locator('.chapter2-actions button').click();
    }
    await snapshot(page, 'desktop-seven-flavours');
    await page.locator('.chapter2-actions button').click();
    assert.equal((await waitNode('z2_2B_001')).state.minigame_results.chapter2_food_match.quality, '惊艳');
    passed.push('matching: shared art, three rounds, saved deck, quality and route');
    for (const nodeId of ['z2_2E_round1', 'z2_2E_round2', 'z2_2E_round3']) {
      const node = chapter.nodes[nodeId];
      page = await scene(nodeId);
      if (nodeId === 'z2_2E_round1') {
        const wrong = node.evidence.findIndex(item => item.id !== node.correct_evidence);
        for (let i = 0; i < 3; i++) {
          await page.locator(`[data-evidence="${wrong}"]`).click(); await page.locator('[data-present]').click();
          if (i === 0) {
            await until(async () => (await state()).state.confrontation_misses[nodeId] === 1, 'miss not saved');
            await browser.close(); browser = null;
            await rpc('resume');
            await until(async () => (await state()).ready, 'confrontation not restored');
            browser = await chromium.connectOverCDP('http://127.0.0.1:58441');
            page = browser.contexts()[0].pages().find(p => p.url().startsWith('http://127.0.0.1'));
            await page.waitForSelector('.is-tried');
            assert.equal((await state()).state.confrontation_misses[nodeId], 1);
          }
        }
        await waitNode(node.fail_next);
        page = await scene(nodeId);
      }
      await rpc('resize', { size: nodeId === 'z2_2E_round2' ? '960x540' : '1280x720' });
      const correct = node.evidence.findIndex(item => item.id === node.correct_evidence);
      await page.locator(`[data-evidence="${correct}"]`).click();
      assert.equal((await state()).node, nodeId);
      await snapshot(page, 'desktop-' + nodeId);
      await page.locator('[data-present]').click();
      await waitNode(node.success_next);
      passed.push(nodeId + ': correct evidence, effects and route');
    }
    page = await scene('z2_hide_game');
    await page.getByRole('button', { name: '压好薄纸', exact: true }).click();
    await page.getByRole('button', { name: '轻涂一笔', exact: true }).click();
    await page.waitForFunction(() => !document.querySelector('[data-assist]').disabled);
    const samples = Number(await page.locator('.rubbing-canvas').getAttribute('data-brush-samples'));
    await until(async () => (await state()).progress.ink.filter(Boolean).length === samples, 'finished stroke did not persist');
    const before = (await state()).progress;
    await browser.close(); browser = null;
    await rpc('resume');
    await until(async () => (await state()).ready, 'rubbing WebView not restored');
    browser = await chromium.connectOverCDP('http://127.0.0.1:58441');
    page = browser.contexts()[0].pages().find(p => p.url().startsWith('http://127.0.0.1'));
    await page.waitForSelector('.rubbing-canvas');
    assert.deepEqual((await state()).progress.ink, before.ink);
    for (let i = 0; i < 15 && (await state()).progress.rubbed.length < 15; i++) await page.getByRole('button', { name: '轻涂一笔', exact: true }).click();
    await page.getByRole('button', { name: '铅印好了，准备揭纸', exact: true }).click();
    await snapshot(page, 'desktop-rubbing');
    await page.getByRole('button', { name: '揭纸，读外公的字', exact: true }).click();
    await page.getByRole('button', { name: chapter.nodes.z2_hide_game.game_config.button, exact: true }).click();
    const completed = await waitNode('z2_hide_002');
    assert.equal(completed.state.minigame_results.chapter2_steamer_rubbing.quality, '惊艳');
    passed.push('rubbing: graphite persisted, peel, quality and route');
    for (let i = 0; i < 50; i++) {
      const s = await state();
      if (s.node === 'z2_end_card') break;
      await rpc('advance'); await rpc('advance');
    }
    assert.equal((await state()).node, 'z2_end_card');
    passed.push('Zhang Siming dialogue through chapter ending');
    assert(!/Traceback|Uncaught|TypeError|ReferenceError/.test(diagnostics), diagnostics);
    fs.writeFileSync(path.join(output, 'desktop-results.json'), JSON.stringify({ passed: true, checks: passed, diagnostics }, null, 2));
    console.log(JSON.stringify({ passed: true, checks: passed }));
  } catch (error) {
    if (browser) {
      for (const page of browser.contexts()[0].pages()) {
        console.error('Desktop page:', (await page.locator('body').innerText().catch(() => '')).slice(0, 1200));
      }
    }
    const failure = await state().catch(() => null);
    console.error('Desktop state:', JSON.stringify(failure && {node: failure.node, ready: failure.ready, stage: failure.progress?.stage, rubbed: failure.progress?.rubbed}));
    throw error;
  } finally {
    if (browser) await browser.close().catch(() => {});
    await rpc('close').catch(() => {});
    child.kill();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
