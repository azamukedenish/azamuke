(() => {
  const applyMeta = (theme) => {
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', theme === 'dark' ? '#0b1120' : '#f8fafc');
  };
  try {
    const stored = localStorage.getItem('azamuke-theme');
    const theme = stored === 'dark' || stored === 'light'
      ? stored
      : (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    document.documentElement.dataset.theme = theme;
    applyMeta(theme);
  } catch (_) {
    document.documentElement.dataset.theme = 'light';
    applyMeta('light');
  }
})();
