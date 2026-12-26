// The sound preview plays only in response to a visitor's tap.
const listen = document.getElementById('listen');
const ping = new Audio('notify.wav');
ping.preload = 'none';
listen.onclick = async () => {
  const message = document.getElementById('sound-status');
  message.textContent = '';
  ping.currentTime = 0;
  try {
    await ping.play();
    listen.classList.add('playing');
    message.classList.add('sr-only');
    message.textContent = '已播放提示音';
  } catch {
    message.classList.remove('sr-only');
    message.textContent = '没能播放，请检查浏览器声音设置。';
  }
};
ping.onended = () => listen.classList.remove('playing');

// Load the real compact display only when the visitor selects it.
const quietDisplay = (() => {
  const screen = document.querySelector('canvas');
  let ready;
  let interval;

  async function initialize() {
    const response = await fetch('ui.wasm');
    if (!response.ok) throw new Error('Display unavailable');
    const { instance } = await WebAssembly.instantiate(await response.arrayBuffer());
    const ui = instance.exports;
    const ctx = screen.getContext('2d');
    const image = ctx.createImageData(480, 800);
    const pixels = new Uint32Array(ui.memory.buffer, ui.pixels(), 480 * 800);
    const frame = new Uint8Array(ui.memory.buffer, ui.frame(), 42);
    const tag = new DataView(frame.buffer, frame.byteOffset, frame.length);
    let nonce = 1;
    const now = () => Math.floor(performance.now());

    function draw() {
      const d = new Date();
      ui.draw(now(), d.getFullYear()*10000 + (d.getMonth()+1)*100 + d.getDate(),
        d.getDay(), d.getHours(), d.getMinutes());
      for (let i=0, j=0; i<pixels.length; i++, j+=4) {
        const c = pixels[i];
        const r = c >> 16, g = (c >> 8) & 255, b = c & 255;
        // Use warm gray for the scenery, keeping the sunset and cabin lights.
        if (g > r || b > r) {
          const gray = (r + 2*g + b) / 4;
          image.data[j] = gray * 1.08;
          image.data[j+1] = gray;
          image.data[j+2] = gray * .93;
        } else {
          image.data[j] = r;
          image.data[j+1] = g;
          image.data[j+2] = b;
        }
        image.data[j+3] = 255;
      }
      ctx.putImageData(image, 0, 0);
    }
    screen.onclick = event => {
      const r = screen.getBoundingClientRect();
      ui.press((event.clientX-r.left)*480/r.width, (event.clientY-r.top)*800/r.height, now());
      draw();
    };
    ui.metrics(23,54,38);
    frame.fill(0);
    frame.set([84,51,80,49,2,1]);
    frame.set([130,1,3], 10);
    return () => {
      tag.setUint32(6, ++nonce);
      ui.receive(now());
      draw();
      clearInterval(interval);
      interval = setInterval(() => {
        if (!document.hidden) draw();
      }, 1000);
    };
  }

  return {
    async show() {
      screen.hidden = false;
      ready ??= initialize();
      try {
        const draw = await ready;
        if (!screen.hidden) draw();
      } catch (error) {
        ready = undefined;
        throw error;
      }
    },
    hide() {
      screen.hidden = true;
      clearInterval(interval);
    }
  };
})();
