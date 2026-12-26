// Resolve from the script so the same build works under a GitHub Pages subpath.
const siteRoot = new URL('.', document.currentScript.src);
const english = document.documentElement.lang === 'en';
const t = (zh, en) => english ? en : zh;

(() => {
  const current = new URL(location.href);
  const key = 't3-pebble.language';
  const valid = lang => ['en','zh'].includes(lang) ? lang : null;
  const requested = valid(current.searchParams.get('lang'));
  let saved;
  try { saved = valid(localStorage.getItem(key)); } catch { /* storage is optional */ }
  const locale = navigator.languages?.[0] || navigator.language || 'en';
  const system = /^zh(?:[-_]|$)/i.test(locale) ? 'zh' : 'en';
  const preferred = requested || (english ? 'en' : saved || system);

  function address(lang) {
    const url = new URL(lang === 'en' ? 'en/' : './', siteRoot);
    url.search = current.search;
    url.searchParams.delete('lang');
    if (lang === 'zh') url.searchParams.set('lang', 'zh');
    url.hash = location.hash;
    return url;
  }
  if (preferred !== t('zh','en')) {
    location.replace(address(preferred));
    return;
  }

  document.addEventListener('DOMContentLoaded', () => {
    for (const link of document.querySelectorAll('[data-language]')) {
      const lang = link.dataset.language;
      const update = () => { link.href = address(lang); };
      update();
      window.addEventListener('hashchange', update);
      link.addEventListener('click', event => {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        try {
          if (valid(lang)) localStorage.setItem(key, lang);
          else localStorage.removeItem(key);
        } catch { /* explicit links still work */ }
      });
    }
  });
})();
