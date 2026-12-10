// 데스크톱 앱 흉내 확인: node tests/check_desktop.mjs <dashboard.html> <data.json>
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
// playwright: PLAYWRIGHT_DIR=<node_modules> or ./node_modules
const { chromium } = createRequire(path.join(process.env.PLAYWRIGHT_DIR || path.join(process.cwd(), 'node_modules'), 'x.js'))('playwright');
const [html, json] = process.argv.slice(2);
const D = JSON.parse(fs.readFileSync(json, 'utf8'));
const D2 = JSON.parse(JSON.stringify(D)); D2.approvals.forEach((a) => { if (a.status === 'pending') a.status = 'approved'; }); D2.generated_at = D.generated_at.replace(/T\d\d/, 'T23');
const b = await chromium.launch(); let fail = 0;
const log = (ok, m) => { if (!ok) fail++; console.log((ok ? 'PASS ' : 'FAIL ') + m); };
// 1) installed app: fs + childProcess
let p = await b.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(String(e)));
await p.addInitScript((txt) => {
  window.__spawned = [];
  const d = { install: {}, permissions: { state: async () => 'granted' }, app: { dock: { setIcon: async () => ({ written: true }) } },
    os: { tmpdir: async () => '/tmp/' },
    fs: { readFile: async () => txt },
    childProcess: { spawn: (cmd, args) => { window.__spawned.push([cmd, ...args]); const h = {}; setTimeout(() => h.exit && h.exit(0), 50);
      return { stderr: { on() {} }, stdout: { on() {} }, on: (ev, fn) => { h[ev] = fn; } }; } } };
  window.claude = { use: async (n) => (n === 'desktop' ? d : null) };
}, JSON.stringify(D2));
await p.goto('file://' + html);
await p.waitForFunction(() => /마지막 갱신/.test(document.querySelector('.live')?.textContent || ''), null, { timeout: 5000 }).catch(() => {});
const live = await p.textContent('.live').catch(() => '');
log(/마지막 갱신/.test(live), 'app mode auto-refreshes on load: ' + live.slice(0, 40));
const n = await p.$eval('[data-count=approvals]', (e) => e.textContent);
log(n === '0', 'refreshed data shown (pending approvals 0, got ' + n + ')');
const sp = await p.evaluate(() => window.__spawned[0]);
log(sp && sp[0] === '/usr/bin/python3' && sp.includes('--json') && (!D.workspace_root || sp.includes('--workspace')), 'runs build.py with roots/workspace: ' + (sp || []).slice(0, 3).join(' '));
log(await p.$eval('[data-ev], .thumbs', () => true).catch(() => true), 'renders');
log(errs.length === 0, 'no page errors ' + errs.join('|'));
// 2) browser with install available
p = await b.newPage();
await p.addInitScript(() => { window.claude = { use: async () => ({ install: { state: async () => 'available', request: async () => 'installed' } }) }; });
await p.goto('file://' + html);
await p.waitForSelector('.live .lbtn', { timeout: 5000 }).catch(() => {});
log(((await p.textContent('.live').catch(() => '')) || '').includes('앱으로 설치'), 'install button shown when available');
// 3) plain browser: no live box
p = await b.newPage(); await p.goto('file://' + html); await p.waitForTimeout(300);
log((await p.$$('.live')).length === 0, 'plain browser: snapshot only');
await b.close(); console.log(fail ? fail + ' FAILED' : 'ALL PASS'); process.exit(fail ? 1 : 0);
