(() => {
  const basePath = document.documentElement.dataset.basePath || '';
  const assetUrl = (name) => `${basePath}/assets/${name}`;
  const themeButton = document.querySelector('.theme-toggle');
  const updateThemeLabel = () => {
    const dark = document.documentElement.dataset.theme === 'dark';
    themeButton.setAttribute('aria-label', `Switch to ${dark ? 'light' : 'dark'} theme`);
    themeButton.title = `Switch to ${dark ? 'light' : 'dark'} theme`;
  };
  updateThemeLabel();
  themeButton.addEventListener('click', () => {
    const theme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = theme;
    try { localStorage.setItem('azamuke-theme', theme); } catch (_) { /* Optional preference. */ }
    updateThemeLabel();
  });

  const menuButton = document.querySelector('.menu-toggle');
  const nav = document.querySelector('.site-nav');
  const setMenu = (open) => {
    menuButton.setAttribute('aria-expanded', String(open));
    menuButton.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
    nav.classList.toggle('is-open', open);
  };
  menuButton.addEventListener('click', () => setMenu(menuButton.getAttribute('aria-expanded') !== 'true'));
  nav.addEventListener('click', (event) => { if (event.target.closest('a')) setMenu(false); });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && menuButton.getAttribute('aria-expanded') === 'true') {
      setMenu(false); menuButton.focus();
    }
  });
  document.addEventListener('click', (event) => {
    if (!event.target.closest('.site-header')) setMenu(false);
  });
  window.matchMedia('(min-width: 1041px)').addEventListener('change', (event) => {
    if (event.matches) setMenu(false);
  });

  const videoDialog = document.querySelector('#video-player');
  const videoFrame = videoDialog.querySelector('.video-player-frame');
  const videoTitle = videoDialog.querySelector('#video-player-title');
  let videoOpener;
  videoDialog.querySelector('.video-close').addEventListener('click', () => videoDialog.close());
  videoDialog.addEventListener('close', () => {
    // Removing the iframe stops audio and playback, including after Escape.
    videoFrame.replaceChildren();
    document.body.classList.remove('video-is-open');
    if (videoOpener?.isConnected) videoOpener.focus({preventScroll: true});
    videoOpener = null;
  });
  videoDialog.addEventListener('click', (event) => {
    if (event.target !== videoDialog) return;
    const bounds = videoDialog.getBoundingClientRect();
    if (event.clientX < bounds.left || event.clientX > bounds.right
      || event.clientY < bounds.top || event.clientY > bounds.bottom) videoDialog.close();
  });
  document.querySelectorAll('[data-video-id]').forEach((button) => {
    button.addEventListener('click', () => {
      const videoId = button.dataset.videoId;
      if (!/^[a-zA-Z0-9_-]{11}$/.test(videoId)) return;
      videoOpener = button;
      videoTitle.textContent = button.dataset.videoTitle;
      const iframe = document.createElement('iframe');
      const source = new URL(`https://www.youtube-nocookie.com/embed/${videoId}`);
      source.search = new URLSearchParams({autoplay: '1', playsinline: '1', rel: '0', origin: location.origin});
      iframe.src = source.href;
      iframe.title = button.dataset.videoTitle;
      iframe.allow = 'accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture; fullscreen';
      iframe.allowFullscreen = true;
      iframe.referrerPolicy = 'strict-origin-when-cross-origin';
      const loading = document.createElement('p');
      loading.className = 'video-loading';
      loading.setAttribute('role', 'status');
      loading.textContent = 'Loading video…';
      iframe.addEventListener('load', () => { loading.hidden = true; });
      videoFrame.replaceChildren(loading, iframe);
      document.body.classList.add('video-is-open');
      videoDialog.showModal();
    });
  });

  const form = document.querySelector('.publication-filters');
  if (form) {
    const search = form.querySelector('[name="q"]');
    const year = form.querySelector('[name="year"]');
    const topics = [...form.querySelectorAll('[data-topic]')];
    const papers = [...document.querySelectorAll('[data-publication]')];
    const count = document.querySelector('.result-count');
    const empty = document.querySelector('.empty-state');
    let topic = 'all';
    const initial = new URLSearchParams(location.search);
    search.value = initial.get('q') || '';
    if ([...year.options].some((option) => option.value === initial.get('year'))) year.value = initial.get('year');
    if (topics.some((button) => button.dataset.topic === initial.get('topic'))) topic = initial.get('topic');
    const filter = () => {
      const query = search.value.trim().toLocaleLowerCase();
      let visible = 0;
      for (const paper of papers) {
        const matches = (!query || paper.textContent.toLocaleLowerCase().includes(query))
          && (year.value === 'all' || paper.dataset.year === year.value)
          && (topic === 'all' || paper.dataset.topics.includes(topic));
        paper.hidden = !matches;
        if (matches) visible++;
      }
      topics.forEach((button) => button.setAttribute('aria-pressed', String(button.dataset.topic === topic)));
      count.textContent = `${visible} ${visible === 1 ? 'publication' : 'publications'}`;
      empty.hidden = visible > 0;
      const params = new URLSearchParams();
      if (query) params.set('q', search.value.trim());
      if (year.value !== 'all') params.set('year', year.value);
      if (topic !== 'all') params.set('topic', topic);
      history.replaceState(null, '', `${location.pathname}${params.size ? '?' + params : ''}${location.hash}`);
    };
    form.addEventListener('submit', (event) => { event.preventDefault(); filter(); });
    search.addEventListener('input', filter);
    year.addEventListener('change', filter);
    topics.forEach((button) => button.addEventListener('click', () => { topic = button.dataset.topic; filter(); }));
    document.querySelector('.reset-filters').addEventListener('click', () => {
      search.value = ''; year.value = 'all'; topic = 'all'; filter(); search.focus();
    });
    filter();
  }

  let toastTimeout;
  const showToast = (message) => {
    const toast = document.querySelector('.toast');
    toast.textContent = message;
    toast.classList.add('is-visible');
    clearTimeout(toastTimeout);
    toastTimeout = setTimeout(() => toast.classList.remove('is-visible'), 3200);
  };
  let citations;
  document.querySelectorAll('.citation-copy').forEach((button) => {
    button.addEventListener('click', async () => {
      try {
        if (!citations) {
          const response = await fetch(assetUrl('citations.json'));
          if (!response.ok) throw new Error('Citation unavailable');
          citations = await response.json();
        }
        const text = citations[button.dataset.citation];
        if (!text) throw new Error('Citation unavailable');
        await navigator.clipboard.writeText(text);
        showToast('Citation copied to clipboard.');
      } catch (_) {
        showToast('Copy unavailable. Download the BibTeX file instead.');
        const list = button.closest('.publication-links');
        if (!list.querySelector('[download]')) {
          const download = document.createElement('a');
          download.href = assetUrl('publications.bib');
          download.download = 'denish-azamuke-publications.bib';
          download.className = 'text-link';
          download.textContent = 'Download BibTeX';
          list.append(download);
          download.focus();
        }
      }
    });
  });
})();
