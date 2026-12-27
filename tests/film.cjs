// Run alongside demo.cjs with Chrome. Local fixtures support seeking via HTTP ranges.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const base = 'https://pebble.test/t3-pebble/';
const root = path.resolve(__dirname, '../docs');
async function run() {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
  try {
    for (const [language,width] of [['zh',390],['en',1280],['zh',1024],['en',320]]) {
      const page = await browser.newPage({locale:language, viewport:{width,height:820}, reducedMotion:'reduce'});
      const issues = [];
      const movies = new Set();
      page.setDefaultTimeout(9000);
      page.on('pageerror', err => issues.push(err.message));
      await page.route('**/*', async route => {
        const request = route.request();
        const url = request.url();
        assert(url.startsWith(base));
        let src = url.slice(base.length).split('?')[0];
        if (!src || src.endsWith('/')) src += 'index.html';
        const file = path.resolve(root, src);
        assert(file.startsWith(root + path.sep));
        if (!src.endsWith('.mp4')) return route.fulfill({path:file});
        movies.add(src);
        const range = request.headers().range;
        if (!range) return route.fulfill({path:file});
        const bytes = fs.readFileSync(file);
        const [,first,last] = range.match(/^bytes=(\d+)-(\d*)$/);
        const end = last ? +last : bytes.length-1;
        return route.fulfill({status:206,contentType:'video/mp4',body:bytes.subarray(+first,end+1),
          headers:{'Content-Range':'bytes '+first+'-'+end+'/'+bytes.length,'Accept-Ranges':'bytes'}});
      });
      await page.goto(base+(language==='en'?'en/':'?lang=zh'));
      const movie = page.locator('#movie');
      const cover = page.locator('.film-cover');
      await cover.waitFor();
      assert.equal(movies.size,0);
      assert(await page.evaluate(() => document.documentElement.scrollWidth<=innerWidth));
      for (const sel of ['.film-info','.film-title']) {
        assert(await page.locator(sel).evaluate(el=>el.offsetLeft+el.offsetWidth<el.parentElement.clientWidth*.39));
      }
      if (process.env.PEBBLE_SHOTS) {
        await page.locator('#film').screenshot({path:process.env.PEBBLE_SHOTS+'/film'+width+'.jpg'});
        await page.evaluate(()=>scrollTo(0,0));
        await page.screenshot({path:process.env.PEBBLE_SHOTS+'/movie-hero'+width+'.jpg'});
      }
      await page.click(width>=1024?'#watch':'.film-cover');
      await page.waitForFunction(()=>document.querySelector('#movie').currentTime>0.12);
      assert.deepEqual([...movies],['film/pebble-'+language+'.mp4']);
      assert.equal(await movie.evaluate(v=>v.videoWidth),1920);
      assert.equal(await movie.evaluate(v=>v.videoHeight),1080);
      assert.equal(await movie.evaluate(v=>v.duration),48);
      await movie.evaluate(v=>{
        for (const track of v.textTracks) track.mode='hidden';
      });
      await page.waitForFunction(()=>[...document.querySelector('video').textTracks].every(track=>track.cues?.length===15));
      await movie.evaluate(v=>{v.currentTime=47.75});
      await page.locator('.film-end').waitFor();
      await page.click('.film-end button');
      await page.waitForFunction(()=>{const v=document.querySelector('video');return !v.paused && v.currentTime>0 && v.currentTime<2});
      await movie.evaluate(v=>{v.currentTime=47.85});
      await page.click('.film-end a');
      await page.waitForURL('**#demo');
      assert(await page.locator('#hand .question').isVisible());
      assert.deepEqual(issues,[]);
      console.log(language,width,'OK');
      await page.close();
    }
  } finally { await browser.close(); }
}
run().catch(e=>{ console.error(e);process.exitCode=1; });
