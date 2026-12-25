const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
(async () => {
  const browser = await chromium.launch();
  try {
    for (const javaScriptEnabled of [true, false]) {
      const page = await browser.newPage({javaScriptEnabled, offline:true});
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      await page.goto(pathToFileURL(__dirname+'/../index.html').href);
      assert.equal(await page.locator('figure figcaption').count(),4);
      assert.equal(await page.getByRole('img').count(),4);
      assert(await page.evaluate(() => {
        const ids = [...document.querySelectorAll('[id]')].map(e=>e.id);
        return new Set(ids).size === ids.length && [...document.querySelectorAll('svg')].every(s=>
          ['aria-labelledby','aria-describedby'].every(attr=>s.contains(document.getElementById(s.getAttribute(attr)))));
      }));
      for (const width of [390,1000]) {
        await page.setViewportSize({width, height:900});
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
        assert.deepEqual(await page.locator('.ds-scroll').evaluateAll(els=>els.map(e=>e.scrollWidth>e.clientWidth)),Array(4).fill(width===390));
      }
      if (javaScriptEnabled) {
        if (process.argv.includes('--snapshot')) await page.screenshot({path:'preview.png',fullPage:true});
        await page.locator('input').press('ArrowRight');
        assert.equal(await page.locator('output').innerText(),'5 ns');
        assert.equal(await page.locator('[data-ds-cursor]').getAttribute('transform'),'translate(410 0)');
        await page.locator('button').click();
        assert.equal(await page.locator('figure').first().evaluate(e=>getComputedStyle(e).color),'rgb(237, 243, 251)');
      }
      await page.emulateMedia({media:'print'});
      await page.setViewportSize({width:550,height:900});
      assert(await page.locator('.ds-scroll').evaluateAll(els=>els.every(e=>e.scrollWidth<=e.clientWidth)));
      assert.deepEqual(errors,[]);
      await page.close();
    }
    console.log('All gallery checks passed');
  } finally { await browser.close(); }
})();
