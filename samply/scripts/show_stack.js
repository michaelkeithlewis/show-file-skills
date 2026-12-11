#!/usr/bin/env node
// Stack one uploaded mix on top of another as versions of one track, and label both versions.
//
//   node show_stack.js <projectId> <bottomStackId> <bottomBoxId> <topBoxId> "<bottom label>" "<top label>"
//
// Use it for show records with two print feeds (for example "Dry Mix" under "Socials Mix"): one link, one set of
// comments, and the version switcher flips mixes at the same playhead. Upload both files first (samply_cli.py upload),
// then run this. The public API cannot move an existing stack under another, so this drives the Samply web app in a
// Chrome that is already logged in:
//   google-chrome --remote-debugging-port=9222 --user-data-dir="$HOME/.samply-chrome"
//   SAMPLY_CDP=http://127.0.0.1:9222 node show_stack.js ...
// Needs Node 18+ and Playwright. Uses the web app's internal store, so it can break when Samply ships.
const { chromium } = require('playwright');

const CDP = process.env.SAMPLY_CDP || 'http://127.0.0.1:9222';
const [P, BASE, BOTTOM, TOP, BL = 'Dry Mix', TL = 'Socials Mix'] = process.argv.slice(2);
if (!P || !BASE || !BOTTOM || !TOP) {
  console.error('usage: show_stack.js <projectId> <bottomStackId> <bottomBoxId> <topBoxId> ["bottom label"] ["top label"]');
  process.exit(2);
}
const kids = (id) => {
  const pr = document.querySelector('#app').__vue_app__.config.globalProperties.$pinia._s.get('project');
  const s = pr.boxSnaps.find((b) => b.id === id);
  if (!s) return null;
  const ch = s.data().children || {};
  return Object.keys(ch).sort().map((k) => [ch[k].ref && ch[k].ref.id, ch[k].name]);
};
const seen = ([a, b]) => {
  const pr = document.querySelector('#app').__vue_app__.config.globalProperties.$pinia._s.get('project');
  return !!pr.boxSnaps.find((x) => x.id === a) && !!pr.boxSnaps.find((x) => x.id === b);
};

(async () => {
  const browser = await chromium.connectOverCDP(CDP);
  const page = await browser.contexts()[0].newPage();
  await page.goto('https://samply.app/project/' + P, { waitUntil: 'domcontentloaded', timeout: 90000 });
  await page.waitForTimeout(12000);
  for (let i = 0; i < 12 && !(await page.evaluate(seen, [BASE, TOP])); i++) await page.waitForTimeout(5000);
  const before = await page.evaluate(kids, BASE);
  if (!before || !before.length) throw new Error('bottom stack not found in the project');
  if (!before.some(([id]) => id === TOP)) {
    const r = await page.evaluate(async ({ BASE, TOP }) => {
      const bx = document.querySelector('#app').__vue_app__.config.globalProperties.$pinia._s.get('boxes');
      if (!bx.currentLevelIsRoot) return 'not at the project root';
      bx.matches = [{ sourceid: TOP, boxid: BASE }];
      await bx.autostack();
      return 'stacked';
    }, { BASE, TOP });
    console.log(r);
    await page.waitForTimeout(6000);
  }
  const after = await page.evaluate(kids, BASE);
  if (!after || !after.some(([id]) => id === TOP)) throw new Error('stack did not land: ' + JSON.stringify(after));
  for (const [id, label] of [[TOP, TL], [BOTTOM, BL]]) {
    await page.evaluate(({ BASE, id, label }) => document.querySelector('#app').__vue_app__.config.globalProperties
      .$pinia._s.get('boxes').updateVersionName(id, label, BASE), { BASE, id, label });
    await page.waitForTimeout(2500);
  }
  console.log(JSON.stringify(await page.evaluate(kids, BASE)));
  await page.close();
  await browser.close();
})().catch((e) => { console.error('ERR ' + e.message); process.exit(1); });
