const $ = selector => document.querySelector(selector);
const gallery = [
  ['handheld', '116 mm 转接版 · 概念渲染，需另做转接板', '米白色小鹅卵石的正面和背面'],
  ['loop-handheld', '106 mm 回弯版 · 概念渲染，仅用于空壳试握', '缩短下边框的回弯版外壳'],
  ['dock', '15° 桌面底座 · 概念渲染，无充电触点', '立在深绿色底座上的提醒屏']
];
let photo = 0;
document.querySelectorAll('[data-move]').forEach(button => {
  button.onclick = () => {
    photo = (photo + Number(button.dataset.move) + gallery.length) % gallery.length;
    const [src, caption, alt] = gallery[photo];
    $('#product').src = 'images/' + src + '.jpg';
    $('#product').alt = alt;
    $('#figure-no').textContent = '0' + (photo + 1) + ' / 03';
    $('#gallery-caption').textContent = caption;
  };
});

if (navigator.clipboard) document.querySelectorAll('pre').forEach(block => {
  const button = document.createElement('button');
  button.className = 'copy';
  button.textContent = '复制';
  button.onclick = async () => {
    try {
      await navigator.clipboard.writeText(block.querySelector('code').textContent);
      button.textContent = '已复制';
    } catch {
      button.textContent = '请手动复制';
    }
    setTimeout(() => { button.textContent = '复制'; }, 1800);
  };
  block.prepend(button);
});

// Only synthetic events enter the same C state machine that runs on the board.
const statusLine = $('#event-state');
async function simulator() {
  const response = await fetch('ui.wasm');
  if (!response.ok) throw new Error('Simulator unavailable');
  const { instance } = await WebAssembly.instantiate(await response.arrayBuffer());
  const app = instance.exports;
  const screen = $('canvas');
  const ctx = screen.getContext('2d');
  const image = ctx.createImageData(480, 800);
  const pixels = new Uint32Array(app.memory.buffer, app.pixels(), 480 * 800);
  const frame = new Uint8Array(app.memory.buffer, app.frame(), 42);
  const tag = new DataView(frame.buffer, frame.byteOffset, frame.length);
  const sound = new Audio('notify.wav');
  let online = true;
  let waiting = false;
  let nonce = 1;
  const now = () => Math.floor(performance.now());

  function draw() {
    const d = new Date();
    app.draw(now(), d.getFullYear()*10000 + (d.getMonth()+1)*100 + d.getDate(),
      d.getDay(), d.getHours(), d.getMinutes());
    for (let i=0, j=0; i<pixels.length; i++, j+=4) {
      const c = pixels[i];
      image.data[j] = c >> 16;
      image.data[j+1] = (c >> 8) & 255;
      image.data[j+2] = c & 255;
      image.data[j+3] = 255;
    }
    ctx.putImageData(image, 0, 0);
  }

  function update() {
    let result = 0;
    if (online) {
      frame.fill(0);
      frame.set([84,51,80,49,waiting ? 2 : 3, Number(waiting)]);
      tag.setUint32(6, nonce);
      frame.set(waiting ? [130,1,3] : [1,2,3], 10);
      result = app.receive(now());
    }
    draw();
    return result;
  }

  function event(ask) {
    online = true;
    $('#disconnect').textContent = '模拟掉线';
    waiting = ask;
    if (ask) nonce++;
    const result = update();
    statusLine.textContent = ask ? (app.muted() ? '新提问 · 提示音已关闭' : '新提问 · 会话 #02 正在等你回答')
      : '已回答 · 三个会话都在工作';
    if (result === 2) {
      sound.currentTime = 0;
      sound.play().catch(() => { statusLine.textContent = '已显示提问 · 浏览器未播放声音'; });
    }
  }

  $('#ask').onclick = () => event(true);
  $('#answer').onclick = () => event(false);
  $('#disconnect').onclick = () => {
    online = !online;
    $('#disconnect').textContent = online ? '模拟掉线' : '重新连接';
    if (!online) app.expire(now()+9000);
    statusLine.textContent = online ? '连接已恢复' : '模拟超过 8.5 秒未收到数据 · 计时仍可用';
    update();
  };

  screen.onclick = e => {
    const rect = screen.getBoundingClientRect();
    const alert = app.alerting(), muted = app.muted();
    app.press((e.clientX-rect.left)*480/rect.width, (e.clientY-rect.top)*800/rect.height, now());
    if (alert && !app.alerting()) statusLine.textContent = '已收起提醒 · 问题仍需回电脑回答';
    if (muted !== app.muted()) statusLine.textContent = app.muted() ? '提示音已关闭' : '提示音已开启';
    draw();
  };
  app.metrics(23,54,38);
  update();
  document.querySelectorAll('.events button').forEach(b => { b.disabled = false; });
  statusLine.textContent = '模拟已连接 · 3 个工作中，0 个等待回答';
  setInterval(() => { if (!document.hidden && !screen.hidden) update(); }, 1000);
}
simulator().catch(() => {
  statusLine.textContent = '模拟器加载失败。请通过官网重试，或在仓库中运行 make demo 打开离线版。';
});
