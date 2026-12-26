// Optional local browser regression. Install Playwright and Chromium, then run node tests/demo.cjs.
const assert = require('node:assert/strict');
const path = require('node:path');
const { chromium } = require('playwright');

async function run() {
  const root = path.resolve(__dirname, '../docs');
  const base = 'https://pebble.test/t3-pebble/';
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
  const errors = [];

  async function open(locale, denyStorage = false) {
    const page = await browser.newPage({ reducedMotion: 'reduce', locale });
    page.setDefaultTimeout(6000);
    page.on('pageerror', e => errors.push(e.message));
    if (denyStorage) await page.addInitScript(() => {
      Object.defineProperty(window, 'localStorage', {get() {throw new Error('blocked');}});
    });
    // Fulfill every request from the local build, including the project path prefix.
    await page.route('**/*', route => {
      const url = new URL(route.request().url());
      const file = path.resolve(root, url.pathname.slice(new URL(base).pathname.length)
        + (url.pathname.endsWith('/') ? 'index.html' : ''));
      if (!url.href.startsWith(base) || !file.startsWith(root + path.sep)) {
        errors.push(url.href);
        return route.abort();
      }
      return route.fulfill({ path: file });
    });
    return page;
  }

  try {
    for (const en of [true, false]) {
      const page = await open(en ? 'en-US' : 'zh-CN');
      await page.goto(base);
      await page.waitForSelector(en ? 'html[lang=en] #hand h3' : 'html[lang=zh-CN] #hand h3');
      const hand = page.locator('#hand');
      const press = name => hand.getByRole('button', { name, exact: true }).click();
      const choices = en ? [
        ['Deduct refunds', ['70k','80k','70k','90k'], 'Week 4 leads · ¥90k'],
        ['Use gross sales', ['70k','80k','100k','90k'], 'Week 3 leads · ¥100k']
      ] : [
        ['扣除退款', ['7万','8万','7万','9万'], '第四周最高，9 万元'],
        ['按下单额', ['7万','8万','10万','9万'], '第三周最高，10 万元']
      ];
      for (const width of [1440, 1024, 768, 390, 320]) {
        await page.setViewportSize({ width, height: 844 });
        assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'overflow '+width);
        if (process.env.PEBBLE_SHOTS && en) {
          await page.evaluate(() => window.scrollTo(0,0));
          await page.screenshot({path:process.env.PEBBLE_SHOTS+'/hero'+width+'.png'});
          await page.locator('.pair').screenshot({path:process.env.PEBBLE_SHOTS+'/pair'+width+'.png'});
          await page.evaluate(() => window.scrollTo(0,0));
        }
        for (const [choice, expected, winner] of choices) {
          const fits = async () => assert(await hand.evaluate(el => el.scrollHeight <= el.clientHeight + 1),
            width+' '+await hand.locator('h3').innerText());
          await fits();
          await press(choice);
          assert.equal(await hand.locator('h3').innerText(), en ? 'Review reply' : '确认回答');
          await fits();
          await press(en ? 'Send reply' : '发送回答');
          await press(en ? 'See results' : '直接看结果');
          assert.equal(await hand.locator('h3').innerText(), winner);
          assert.deepEqual(await hand.locator('.weekly i').evaluateAll(bars =>
            bars.map(bar => bar.dataset.value)), expected);
          await fits();
          await press(en ? 'Try another answer' : '换个答案试试');
        }
      }

      await press(en ? 'Write a reply' : '自己回答');
      await hand.locator('textarea').fill('Add refunds');
      await press(en ? 'Review' : '检查内容');
      await press(en ? 'Send reply' : '发送回答');
      assert.match(await hand.innerText(), en ? /Preview only/ : /仅供预览/);
      assert.equal(await hand.locator('.weekly').count(), 0);
      await page.click('[data-scene="idea"]');
      await press(en ? 'Use an example' : '填入示例想法');
      await press(en ? 'Review' : '检查内容');
      await press(en ? 'Start task' : '创建并开始');
      await press(en ? 'View tasks' : '查看任务列表');
      assert.match(await hand.innerText(), en ? /Queued/ : /已排队/);
      await page.click('#reset');
      await press(choices[0][0]);
      await press(en ? 'Send reply' : '发送回答');
      await page.waitForSelector('[data-state="done"]');
      await page.click('[data-scene="quiet"]');
      await page.waitForFunction(() =>
        document.querySelector('canvas').getContext('2d').getImageData(180,200,1,1).data[3] === 255);
      if (en) assert.doesNotMatch(await page.locator('main').innerText(), /[一-龥]/);
      await page.close();
    }

    for (const [locale, denied] of [['zh-TW',false], ['fr-FR',false], ['de-DE',true]]) {
      const page = await open(locale, denied);
      const check = async en => page.waitForSelector(en ? 'html[lang=en] #hand h3' : 'html[lang=zh-CN] #hand h3');
      const en = !locale.startsWith('zh');
      await page.goto(base+'?ref=share#demo');
      await check(en);
      await page.click('.language');
      await check(!en);
      assert.match(page.url(), /ref=share.*#demo$/);
      await page.goto(base);
      await check(denied ? en : !en);
      await page.click('[data-language=auto]');
      await check(en);
      await page.goto(base+'en/');
      await check(true);
      await page.goto(base+'?lang=zh');
      await check(false);
      await page.close();
    }
    assert.deepEqual(errors, []);
    console.log('OK: bilingual demo, five widths, choices, free text, new tasks, alerts, locale, storage and share links');
  } finally {
    await browser.close();
  }
}
run().catch(error => { console.error(error); process.exitCode = 1; });
