// 화면 확인: node tests/check_ui.mjs <html> <data.json> <shots_dir> [node_modules]  (또는 PLAYWRIGHT_DIR, 기본 ./node_modules)
// <html> 은 데이터가 들어간 결과 파일. 1280/390px × 밝은/어두운 모드로 검사하고 스크린샷을 남긴다.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const [html, json, shots, pwDir = process.env.PLAYWRIGHT_DIR || path.join(process.cwd(), 'node_modules')] = process.argv.slice(2);
if (!html || !json || !shots) { console.error('usage: node check_ui.mjs <html> <data.json> <shots_dir> [node_modules]'); process.exit(2); }
const { chromium } = createRequire(path.join(pwDir, 'x.js'))('playwright');
const D = JSON.parse(fs.readFileSync(json, 'utf8'));
const arr = (x) => (Array.isArray(x) ? x : []);

// 기대값을 JSON 에서 따로 계산
const unv = new Set();
arr(D.tasks).forEach((t) => arr(t.unverified).forEach((u) => { if (!u.status || u.status === 'open') unv.add(String(u.text ?? '').replace(/\s+/g, '')); }));
const expect = { approvals: arr(D.approvals).filter((a) => a.status === 'pending').length, unverified: unv.size };
const fids = arr(D.features).map((f) => f.id);

fs.mkdirSync(shots, { recursive: true });
const browser = await chromium.launch();
let fail = 0;
const log = (ok, msg) => { if (!ok) fail++; console.log((ok ? 'PASS ' : 'FAIL ') + msg); };
const FONT = /^https:\/\/fonts\.(googleapis|gstatic)\.com\//;
for (const width of [1280, 390]) {
  for (const scheme of ['light', 'dark']) {
    const page = await browser.newPage({ viewport: { width, height: 900 }, colorScheme: scheme });
    const errors = [];
    page.on('console', (m) => { if (m.type() === 'error' && !/fonts\./.test(m.text())) errors.push(m.text()); });
    page.on('pageerror', (e) => errors.push(String(e)));
    page.on('request', (r) => { const u = r.url(); if (!u.startsWith('file:') && !u.startsWith('data:') && !FONT.test(u)) errors.push('network: ' + u); });
    await page.goto('file://' + path.resolve(html));
    await page.waitForSelector('[data-count]');
    const tag = `${width}-${scheme}`;
    const counts = await page.$$eval('[data-count]', (els) => Object.fromEntries(els.map((e) => [e.dataset.count, Number(e.textContent)])));
    for (const k of Object.keys(expect)) log(counts[k] === expect[k], `${tag} inbox ${k} = ${counts[k]} (json ${expect[k]})`);
    const rows = await page.$$eval('main [data-kind=approval], main [data-kind=unverified]', (e) => e.length);
    log(rows === expect.approvals + expect.unverified, `${tag} inbox rows ${rows}`);
    const stats = await page.$$eval('[data-stat]', (els) => Object.fromEntries(els.map((e) => [e.dataset.stat, Number(e.querySelector('.v').textContent)])));
    const want = { decisions: arr(D.decisions).length, tasks: arr(D.tasks).length, evidence: arr(D.evidence).length, calls: arr(D.activity?.buckets).reduce((a, b) => a + (b.count || 0), 0) };
    for (const k of Object.keys(want)) log(stats[k] === want[k], `${tag} stat ${k} = ${stats[k]} (json ${want[k]})`);
    const ov = await page.evaluate(() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]);
    log(ov[0] <= ov[1], `${tag} no horizontal overflow (${ov[0]} <= ${ov[1]})`);
    const small = await page.evaluate(() => {
      const bad = new Set();
      document.querySelectorAll('body *').forEach((e) => {
        if (![...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) return;
        if (!e.getClientRects().length) return;
        const fs = parseFloat(getComputedStyle(e).fontSize);
        if (fs < 12) bad.add(e.tagName + '.' + e.className + ' ' + fs);
      });
      return [...bad];
    });
    log(small.length === 0, `${tag} no visible text under 12px ${small.slice(0, 3).join(', ')}`);
    await page.screenshot({ path: path.join(shots, `dashboard-${tag}.png`), fullPage: true });
    if (width === 1280 && scheme === 'light') {
      // 기능마다 결정 수를 합치면 전체와 같아야 한다(빠지거나 겹치는 기록 없음)
      let total = 0;
      for (const nav of await page.$$eval('[data-nav]', (e) => e.map((x) => x.dataset.nav).filter((v) => v !== 'inbox'))) {
        await page.click(`[data-nav="${nav}"]`);
        await page.click('[data-tab=decisions]');
        total += await page.$$eval('main [data-kind=decision]', (e) => e.length);
      }
      log(total === arr(D.decisions).length, `decisions across features ${total} (json ${arr(D.decisions).length})`);
      // 저장소 필터 · 기간 필터
      await page.click('[data-nav="inbox"]');
      const fr = arr(D.repos).map((r) => r.id).slice(-1)[0];
      await page.click(`[data-repo="${fr}"]`);
      const fd = await page.$eval('[data-stat=decisions] .v', (e) => Number(e.textContent));
      const wantD = arr(D.decisions).filter((d) => arr(d.refs).some((r) => r.repo === fr)).length;
      log(fd === wantD, `repo filter ${fr}: decisions ${fd} (json ${wantD})`);
      await page.click('[data-repo=""]');
      await page.selectOption('#period', '1');
      const today = String(D.generated_at).slice(0, 10);
      const fc = await page.$eval('[data-stat=calls] .v', (e) => Number(e.textContent));
      const wantC = arr(D.activity?.buckets).filter((b) => b.date === today).reduce((a, b) => a + (b.count || 0), 0);
      log(fc === wantC, `period today: calls ${fc} (json ${wantC})`);
      await page.selectOption('#period', '0');
      if (fids.length) {
        await page.click(`[data-nav="${fids[0]}"]`);
        await page.click('main [data-row]');
        const open = await page.$eval('#drawer', (d) => d.classList.contains('open'));
        await page.keyboard.press('Escape');
        const closed = await page.$eval('#drawer', (d) => !d.classList.contains('open'));
        log(open && closed, 'row opens drawer, Esc closes it');
        await page.click('main [data-row]');
        await page.keyboard.press('j'); await page.keyboard.press('j');
        const selIdx = await page.$$eval('main [data-row]', (e) => e.findIndex((r) => r.getAttribute('aria-selected') === 'true'));
        log(selIdx === 2, `j twice selects row 2 (got ${selIdx})`);
        await page.keyboard.press('Escape');
        const tabbable = await page.$eval('#drawer', (d) => d.inert);
        log(tabbable, 'closed drawer is inert');
        await page.click('[data-tab=evidence]');
        const n0 = await page.$$eval('[data-ev]', (e) => e.length);
        const more = await page.$('button.more');
        if (more) { await more.click(); const n1 = await page.$$eval('[data-ev]', (e) => e.length); log(n1 > n0, `더 보기 evidence ${n0} -> ${n1}`); }
      }
    }
    log(errors.length === 0, `${tag} console errors ${errors.length} ${errors.slice(0, 3).join(' | ')}`);
    await page.close();
  }
}
// 자리표시가 그대로인 틀 파일은 빈 화면 안내
const tpl = path.join(path.dirname(new URL(import.meta.url).pathname), '..', 'template.html');
const page = await browser.newPage();
const errs = []; page.on('pageerror', (e) => errs.push(String(e)));
await page.goto('file://' + tpl);
const empty = await page.textContent('body');
log(/아직 데이터가 없습니다/.test(empty) && errs.length === 0, 'raw template shows empty state');
await browser.close();
console.log(fail ? `${fail} FAILED` : 'ALL PASS');
process.exit(fail ? 1 : 0);
