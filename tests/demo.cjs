// Optional browser regression. Install Playwright and Chromium, then run node tests/demo.cjs.
const assert = require('node:assert/strict');
const path = require('node:path');
const { chromium } = require('playwright');

async function run() {
  const root = path.resolve(__dirname, '../docs');
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
  try {
    const page = await browser.newPage({ reducedMotion: 'reduce' });
    const errors = [];
    page.setDefaultTimeout(6000);
    page.on('pageerror', e => errors.push(e.message));
    // Serve fixtures straight from disk. An accidental third-party request fails this test.
    await page.route('**/*', route => {
      const url = new URL(route.request().url());
      const file = path.resolve(root, url.pathname.slice(1) || 'index.html');
      if (url.origin !== 'https://pebble.test' || !file.startsWith(root + path.sep)) {
        errors.push(url.origin);
        return route.abort();
      }
      return route.fulfill({ path: file });
    });

    await page.goto('https://pebble.test/');
    const hand = page.locator('#hand');
    const press = name => hand.getByRole('button', { name, exact: true }).click();
    for (const width of [1280, 768, 390, 320]) {
      await page.setViewportSize({ width, height: 844 });
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      for (const [choice, expected, winner] of [
        ['扣除退款', ['7万','8万','7万','9万'], '第四周最高，9 万元'],
        ['按下单额', ['7万','8万','10万','9万'], '第三周最高，10 万元']
      ]) {
        await press(choice);
        assert.equal(await hand.locator('h3').innerText(), '确认回答');
        await press('发送回答');
        await press('直接看结果');
        assert.equal(await hand.locator('h3').innerText(), winner);
        assert.deepEqual(await hand.locator('.weekly i').evaluateAll(bars =>
          bars.map(bar => bar.dataset.value)), expected);
        assert(await hand.evaluate(el => el.scrollHeight <= el.clientHeight + 1));
        await press('换个答案试试');
      }
    }

    await press('自己回答');
    await hand.locator('textarea').fill('再补一列退款');
    await press('检查内容');
    await press('发送回答');
    assert.match(await hand.innerText(), /仅供预览/);
    assert.equal(await hand.locator('.weekly').count(), 0);
    await page.click('[data-scene="idea"]');
    await press('填入示例想法');
    await press('检查内容');
    await press('创建并开始');
    await press('查看任务列表');
    assert.match(await hand.innerText(), /已排队/);
    await page.click('#reset');
    await press('扣除退款');
    await press('发送回答');
    await page.waitForSelector('[data-state="done"]');
    await page.click('[data-scene="quiet"]');
    await page.waitForFunction(() =>
      document.querySelector('canvas').getContext('2d').getImageData(180,200,1,1).data[3] === 255);
    assert.deepEqual(errors, []);
    console.log('OK: local demo, four widths, both answers, free text, new task and compact mode');
  } finally {
    await browser.close();
  }
}

run().catch(error => { console.error(error); process.exitCode = 1; });
