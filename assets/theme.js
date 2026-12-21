// Apply the saved palette before loading styles, including after guide navigation.
(() => {
  const key = 'china-guide:theme:v2';
  const requested = new URLSearchParams(location.search).get('theme');
  let theme = 'light';
  try {
    theme = localStorage.getItem(key) || theme;
  } catch {}
  function apply(value) {
    const dark = value === 'dark';
    document.documentElement.dataset.theme = dark ? 'dark' : 'light';
    document.querySelector('meta[name="theme-color"]').content = dark ? '#091313' : '#ffffff';
    try {
      localStorage.setItem(key, dark ? 'dark' : 'light');
    } catch {}
  }
  apply(requested === 'dark' || requested === 'light' ? requested : theme);
  document.addEventListener('DOMContentLoaded', () => {
    const button = document.getElementById('theme');
    function label() {
      const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      button.title = 'Switch to ' + next + ' mode';
      button.setAttribute('aria-label', button.title);
    }
    label();
    button.hidden = false;
    button.addEventListener('click', () => {
      apply(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');
      label();
      const url = new URL(location.href);
      if (url.searchParams.has('theme')) {
        url.searchParams.set('theme', document.documentElement.dataset.theme);
        history.replaceState(null, '', url);
      }
    });
  });
})();
