const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const img = path.join(__dirname, '..', 'img');
  const meta = JSON.parse(fs.readFileSync(path.join(__dirname, 'sizes.json')));
  const b = await chromium.launch();
  for (const m of meta) {
    const svg = fs.readFileSync(path.join(img, m.name + '.svg'), 'utf8');
    const pg = await b.newPage({ viewport: { width: m.w, height: m.h }, deviceScaleFactor: 2 });
    await pg.setContent(`<html><body style="margin:0">${svg}</body></html>`);
    await pg.screenshot({ path: path.join(img, m.name + '.png'), clip: { x: 0, y: 0, width: m.w, height: m.h } });
    await pg.close();
  }
  await b.close();
})();
