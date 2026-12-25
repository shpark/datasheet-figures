// Run from the repository root. Use --export to refresh the PNGs.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');

(async () => {
  const dir = 'samples/';
  const files = fs.readdirSync(dir).filter(f => f.endsWith('.svg'));
  const index = fs.readFileSync(dir+'README.md', 'utf8');
  const browser = await chromium.launch();
  const issues = [];
  try {
    const page = await browser.newPage({offline:true, colorScheme:'light', deviceScaleFactor:2,
                                       viewport:{width:1080,height:800}});
    for (const file of files) {
      const png = file.replace(/\.svg$/, '.png');
      assert(index.includes('('+file+')') && index.includes('('+png+')'), file);
      await page.goto(pathToFileURL(dir+file).href);
      const svg = page.locator('svg');
      assert.equal(await svg.count(), 1, file);
      await page.evaluate(async () => {
        await Promise.all([...document.fonts].map(face => face.load()));
        await document.fonts.ready;
      });
      const {warnings, ratio} = await svg.evaluate(el => {
        const failures = [];
        for (const a of ['aria-labelledby','aria-describedby']) {
          if (!document.getElementById(el.getAttribute(a))?.textContent) failures.push(a);
        }
        if (![...document.fonts].some(f => f.family.includes('Open Sans') && f.status==='loaded')) failures.push('font not ready');
        if (el.viewBox.baseVal.width > 760) failures.push('invalid canvas');
        const frame = el.getBoundingClientRect();
        const labels = [...el.querySelectorAll('text')];
        const {width, height} = el.viewBox.baseVal;
        for (const t of el.querySelectorAll('text, tspan')) {
          const size = parseFloat(getComputedStyle(t).fontSize);
          const target = t.matches('.ds-small') ? 12 : 14;
          if (Math.abs(size - target) > 0.01) failures.push('unexpected label size for '+t.textContent);
        }
        for (const [i,t] of labels.entries()) {
          const r = t.getBoundingClientRect();
          if (r.left<frame.left || r.right>frame.right || r.top<frame.top || r.bottom>frame.bottom)
            failures.push('clipped '+t.textContent);
          for (const other of labels.slice(i+1)) {
            const s = other.getBoundingClientRect();
            if (Math.min(r.right,s.right)-Math.max(r.left,s.left)>1 &&
                Math.min(r.bottom,s.bottom)-Math.max(r.top,s.top)>1)
              failures.push(t.textContent+' overlaps '+other.textContent);
          }
        }
        return {warnings:failures, ratio:height/width};
      });
      if (warnings.length) issues.push([file, warnings]);
      if (process.argv.includes('--export')) {
        await svg.evaluate(el => {el.style.width='1050px'; el.style.height='auto';});
        await svg.screenshot({path:dir+png});
      }
      const data = fs.readFileSync(dir+png);
      assert.equal(data.readUInt32BE(16),2100,png);
      // The browser rounds the screenshot out to whole CSS pixels at 2x.
      assert(Math.abs(data.readUInt32BE(20) - 2100*ratio) <= 2, 'PNG aspect ratio for '+png);
    }
    assert.deepEqual(issues,[]);
    console.log(files.length+' indexed SVG and PNG pairs checked');
  } finally {await browser.close();}
})();
