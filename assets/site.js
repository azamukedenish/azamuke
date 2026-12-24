(() => {
  const basePath = document.documentElement.dataset.basePath || '';
  const assetUrl = (name) => `${basePath}/assets/${name}`;

  // Theme switching with browser chrome sync
  const themeButton = document.querySelector('.theme-toggle');
  const themeMeta = document.querySelector('meta[name="theme-color"]');
  const syncThemeUI = () => {
    const dark = document.documentElement.dataset.theme === 'dark';
    if (themeButton) {
      themeButton.setAttribute('aria-label', `Switch to ${dark ? 'light' : 'dark'} theme`);
      themeButton.title = `Switch to ${dark ? 'light' : 'dark'} theme`;
    }
    if (themeMeta) themeMeta.setAttribute('content', dark ? '#101c23' : '#f7f5ee');
  };
  syncThemeUI();
  themeButton?.addEventListener('click', () => {
    const theme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = theme;
    try { localStorage.setItem('azamuke-theme', theme); } catch (_) { /* Optional preference. */ }
    syncThemeUI();
  });

  // Sticky header scroll elevation
  const siteHeader = document.querySelector('.site-header');
  if (siteHeader) {
    const onScroll = () => siteHeader.classList.toggle('is-scrolled', window.scrollY > 12);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  // Mobile navigation drawer with backdrop
  const menuButton = document.querySelector('.menu-toggle');
  const nav = document.querySelector('.site-nav');
  const navBackdrop = document.querySelector('.nav-backdrop');
  const setMenu = (open) => {
    if (!menuButton || !nav) return;
    menuButton.setAttribute('aria-expanded', String(open));
    menuButton.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
    nav.classList.toggle('is-open', open);
    document.body.classList.toggle('nav-is-open', open);
  };
  menuButton?.addEventListener('click', () => setMenu(menuButton.getAttribute('aria-expanded') !== 'true'));
  nav?.addEventListener('click', (event) => { if (event.target.closest('a')) setMenu(false); });
  navBackdrop?.addEventListener('click', () => setMenu(false));
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && menuButton?.getAttribute('aria-expanded') === 'true') {
      setMenu(false);
      menuButton.focus();
    }
  });
  document.addEventListener('click', (event) => {
    if (menuButton?.getAttribute('aria-expanded') === 'true' && !event.target.closest('.site-header')) {
      setMenu(false);
    }
  });
  window.matchMedia('(min-width: 1025px)').addEventListener('change', (event) => {
    if (event.matches) setMenu(false);
  });

  // Shared accessible dialog backdrop-dismiss helper
  const wireBackdropDismiss = (dialog) => {
    dialog.addEventListener('click', (event) => {
      if (event.target !== dialog) return;
      const bounds = dialog.getBoundingClientRect();
      if (event.clientX < bounds.left || event.clientX > bounds.right
        || event.clientY < bounds.top || event.clientY > bounds.bottom) {
        dialog.close();
      }
    });
  };

  // On-page YouTube video player dialog
  const videoDialog = document.querySelector('#video-player');
  if (videoDialog) {
    const videoFrame = videoDialog.querySelector('.video-player-frame');
    const videoTitle = videoDialog.querySelector('#video-player-title');
    let videoOpener;
    videoDialog.querySelector('.video-close').addEventListener('click', () => videoDialog.close());
    videoDialog.addEventListener('close', () => {
      videoFrame.replaceChildren();
      document.body.classList.remove('video-is-open');
      if (videoOpener?.isConnected) videoOpener.focus({ preventScroll: true });
      videoOpener = null;
    });
    wireBackdropDismiss(videoDialog);
    document.querySelectorAll('[data-video-id]').forEach((button) => {
      button.addEventListener('click', () => {
        const videoId = button.dataset.videoId;
        if (!/^[a-zA-Z0-9_-]{11}$/.test(videoId)) return;
        videoOpener = button;
        videoTitle.textContent = button.dataset.videoTitle;
        const iframe = document.createElement('iframe');
        const source = new URL(`https://www.youtube-nocookie.com/embed/${videoId}`);
        source.search = new URLSearchParams({ autoplay: '1', playsinline: '1', rel: '0', origin: location.origin });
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
  }

  // On-page project figure lightbox dialog (progressively enhances direct image links)
  const imageDialog = document.querySelector('#image-lightbox');
  if (imageDialog) {
    const stage = imageDialog.querySelector('.image-lightbox-stage');
    const titleEl = imageDialog.querySelector('#image-lightbox-title');
    const categoryEl = imageDialog.querySelector('#image-lightbox-category');
    const captionEl = imageDialog.querySelector('#image-lightbox-caption');
    const originalLink = imageDialog.querySelector('#image-lightbox-original');
    let lightboxOpener;
    imageDialog.querySelector('.image-close').addEventListener('click', () => imageDialog.close());
    imageDialog.addEventListener('close', () => {
      stage.replaceChildren();
      document.body.classList.remove('lightbox-is-open');
      if (lightboxOpener?.isConnected) lightboxOpener.focus({ preventScroll: true });
      lightboxOpener = null;
    });
    wireBackdropDismiss(imageDialog);
    document.querySelectorAll('.project-image-trigger').forEach((trigger) => {
      trigger.addEventListener('click', (event) => {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return;
        event.preventDefault();
        const src = trigger.getAttribute('href');
        if (!src) return;
        lightboxOpener = trigger;
        const alt = trigger.dataset.lightboxAlt || '';
        titleEl.textContent = trigger.dataset.lightboxTitle || '';
        categoryEl.textContent = trigger.dataset.lightboxCategory || '';
        captionEl.textContent = alt;
        captionEl.hidden = !alt;
        originalLink.setAttribute('href', src);
        stage.classList.toggle('is-illustration', trigger.dataset.lightboxIllustration === 'true');
        const img = document.createElement('img');
        img.src = src;
        img.alt = alt;
        stage.replaceChildren(img);
        document.body.classList.add('lightbox-is-open');
        imageDialog.showModal();
      });
    });
  }

  // Publication catalog filters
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
        if (matches) {
          paper.classList.add('is-revealed');
          visible++;
        }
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

  // Toast notifications & citation copying with inline confirmation
  let toastTimeout;
  const showToast = (message) => {
    const toast = document.querySelector('.toast');
    if (!toast) return;
    toast.textContent = message;
    toast.classList.add('is-visible');
    clearTimeout(toastTimeout);
    toastTimeout = setTimeout(() => toast.classList.remove('is-visible'), 3200);
  };

  let citations;
  document.querySelectorAll('.citation-copy').forEach((button) => {
    let resetTimer;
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
        const label = button.querySelector('.copy-label');
        button.classList.add('is-copied');
        if (label) label.textContent = 'Copied';
        clearTimeout(resetTimer);
        resetTimer = setTimeout(() => {
          button.classList.remove('is-copied');
          if (label) label.textContent = 'Copy citation';
        }, 2200);
      } catch (_) {
        showToast('Copy unavailable. Download the BibTeX file instead.');
        const list = button.closest('.publication-links');
        if (list && !list.querySelector('[download]')) {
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

  // Progressive scroll-reveal animations (skipped when reduced motion is preferred)
  const revealNodes = [...document.querySelectorAll('[data-reveal]')];
  if (revealNodes.length && 'IntersectionObserver' in window
    && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    document.documentElement.classList.add('js-reveal');
    const observer = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-revealed');
          observer.unobserve(entry.target);
        }
      }
    }, { rootMargin: '0px 0px 80px 0px', threshold: 0.01 });

    const vh = window.innerHeight || 900;
    for (const node of revealNodes) {
      if (node.getBoundingClientRect().top < vh * 0.92) {
        node.classList.add('is-revealed');
      } else {
        observer.observe(node);
      }
    }
  }
})();
