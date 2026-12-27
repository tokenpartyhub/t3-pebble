// The sound preview plays only in response to a visitor's tap.
const listen = document.getElementById('listen');
const ping = new Audio(new URL('notify.wav', siteRoot));
ping.preload = 'none';
listen.onclick = async () => {
  const message = document.getElementById('sound-status');
  message.textContent = '';
  ping.currentTime = 0;
  try {
    await ping.play();
    listen.classList.add('playing');
    message.classList.add('sr-only');
    message.textContent = t('已播放提示音', 'Playing alert sound');
  } catch {
    message.classList.remove('sr-only');
    message.textContent = t('没能播放，请检查浏览器声音设置。', 'Check the sound settings in your browser and try again.');
  }
};
ping.onended = () => listen.classList.remove('playing');

// Load the real compact display only when the visitor selects it.
const quietDisplay = (() => {
  const screen = document.querySelector('canvas');
  let ready;
  let interval;

  async function initialize() {
    const response = await fetch(new URL('ui.wasm?v=7', siteRoot));
    if (!response.ok) throw new Error('Display unavailable');
    const { instance } = await WebAssembly.instantiate(await response.arrayBuffer());
    const ui = instance.exports;
    ui.language(english ? 1 : 0);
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
        image.data[j] = c >> 16;
        image.data[j+1] = (c >> 8) & 255;
        image.data[j+2] = c & 255;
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

// Keep both the soundtrack and the download opt-in.
(() => {
  const film = document.getElementById('film');
  const video = document.getElementById('movie');
  const watch = document.getElementById('watch');
  const cover = film.querySelector('.film-cover');
  const end = film.querySelector('.film-end');
  const failed = film.querySelector('.film-error');
  const replay = end.querySelector('button');

  function fail() {
    end.hidden = cover.hidden = true;
    failed.hidden = false;
  }

  async function play() {
    end.hidden = cover.hidden = true;
    video.controls = true;
    video.focus({preventScroll: true});
    try {
      await video.play();
    } catch (error) {
      // A browser may require a second gesture on the native controls.
      if (error.name !== 'NotAllowedError' && error.name !== 'AbortError') fail();
    }
  }
  cover.hidden = false;
  video.controls = false;
  watch.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    film.scrollIntoView({block: 'center'});
    if (!video.error) play();
  });
  cover.onclick = replay.onclick = play;
  video.addEventListener('play', () => {
    ping.pause();
    listen.classList.remove('playing');
    cover.hidden = end.hidden = failed.hidden = true;
    video.controls = true;
  });
  video.addEventListener('ended', () => {
    video.controls = false;
    end.hidden = false;
    if (document.activeElement === video) replay.focus({preventScroll: true});
  });
  video.addEventListener('error', fail);
  if (video.error) fail();
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting && !video.paused && !document.fullscreenElement &&
          !video.webkitDisplayingFullscreen && !document.pictureInPictureElement) video.pause();
    }).observe(video);
  }
})();
