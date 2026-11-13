(() => {
  const key = 'talentiq-theme';
  let initial = 'dark';
  try {
    if (localStorage.getItem(key) === 'light') initial = 'light';
  } catch (_err) { /* browser storage may be disabled */ }
  const root = document.documentElement;
  root.dataset.theme = initial;
  const toggle = document.getElementById('themeToggle');
  const sync = () => {
    if (!toggle) return;
    const isDark = root.dataset.theme !== 'light';
    toggle.setAttribute('aria-label', isDark ? 'Switch to white and blue theme' : 'Switch to black and blue theme');
    toggle.title = isDark ? 'Switch to Frost White' : 'Switch to Navy Night';
    const label = toggle.querySelector('span');
    if (label) label.textContent = isDark ? 'Light mode' : 'Dark mode';
  };
  toggle?.addEventListener('click', () => {
    const next = root.dataset.theme === 'light' ? 'dark' : 'light';
    root.dataset.theme = next;
    try { localStorage.setItem(key, next); } catch (_err) { /* optional preference */ }
    sync();
  });
  sync();
})();
