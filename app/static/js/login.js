(() => {
  const init = () => {
    window.lucide?.createIcons?.();
    const control = document.getElementById('revealPassword');
    const password = document.getElementById('password');
    control?.addEventListener('click', () => {
      if (!password) return;
      const visible = password.type === 'password';
      password.type = visible ? 'text' : 'password';
      control.setAttribute('aria-pressed', String(visible));
      control.setAttribute('aria-label', visible ? 'Hide password' : 'Show password');
    });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
