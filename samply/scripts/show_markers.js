#!/usr/bin/env node
// Write song markers onto a Samply track as range comments (start to end), one per song.
//
//   node show_markers.js <projectId> <stackId> <boxId> notes.json
//
// notes.json = [[start_s, end_s, "1. Song Title"], ...], seconds from the start of the file. boxId is the version the
// comments hang on (use the top version). A comment whose text already exists is skipped, so re-runs are safe.
// The public API has no comment endpoint, so this drives the Samply web app in a Chrome that is already logged in:
//   SAMPLY_CDP=http://127.0.0.1:9222 node show_markers.js ...
// Needs Node 18+ and Playwright. Uses the web app's internal store, so it can break when Samply ships.
const fs = require('fs');
const { chromium } = require('playwright');

const CDP = process.env.SAMPLY_CDP || 'http://127.0.0.1:9222';
const [P, STACK, BOX, FILE] = process.argv.slice(2);
if (!P || !STACK || !BOX || !FILE) {
  console.error('usage: show_markers.js <projectId> <stackId> <boxId> notes.json');
  process.exit(2);
}
const NOTES = JSON.parse(fs.readFileSync(FILE, 'utf8'));

(async () => {
  const browser = await chromium.connectOverCDP(CDP);
  const page = await browser.contexts()[0].newPage();
  await page.goto('https://samply.app/project/' + P, { waitUntil: 'domcontentloaded', timeout: 90000 });
  await page.waitForTimeout(12000);
  const out = await page.evaluate(async ({ P, STACK, BOX, NOTES }) => {
    const c = document.querySelector('#app').__vue_app__.config.globalProperties.$pinia._s.get('comment');
    c.init({ projectid: P, boxid: BOX, stackid: STACK });
    await new Promise((r) => setTimeout(r, 4000));
    const have = (c.commentDocs || []).map((d) => d.data().message);
    let made = 0;
    for (const [t0, t1, msg] of NOTES) {
      if (have.includes(msg)) continue;
      c.timeStart = t0;
      c.timeEnd = t1;
      await c.createComment({ message: msg });
      made++;
    }
    await new Promise((r) => setTimeout(r, 4000));
    return { made, comments: (c.commentDocs || []).map((d) => { const x = d.data(); return [x.audioTimestamp, x.audioTimestampEnd, x.message]; }) };
  }, { P, STACK, BOX, NOTES });
  console.log(JSON.stringify(out));
  await page.close();
  await browser.close();
})().catch((e) => { console.error('ERR ' + e.message); process.exit(1); });
