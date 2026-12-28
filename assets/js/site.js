/* Enhancements only. Every page reads completely without this file. */
(() => {
  /* Retinal layers: point at the drawing, or use the buttons on the software page. */
  document.querySelectorAll('[data-layers]').forEach((root) => {
    const svg = root.querySelector('svg');
    const bands = [...svg.querySelectorAll('.band')];
    const buttons = [...root.querySelectorAll('[data-select]')];
    const name = root.querySelector('[data-layers-name]');
    const restingName = name && name.textContent;
    let chosen = null;
    const show = (key) => {
      bands.forEach((band) => band.classList.toggle('is-on', band.dataset.layer === key));
      buttons.forEach((button) => button.setAttribute('aria-pressed', String(button.dataset.select === key)));
      const band = bands.find((item) => item.dataset.layer === key);
      if (name) name.textContent = band ? band.dataset.name : restingName;
    };
    const point = (event) => {
      const band = event.target.closest('.band');
      show(band ? band.dataset.layer : chosen);
    };
    svg.addEventListener('pointermove', point);
    svg.addEventListener('pointerdown', (event) => {
      const band = event.target.closest('.band');
      if (band) chosen = band.dataset.layer;
      point(event);
    });
    svg.addEventListener('pointerleave', () => show(chosen));
    buttons.forEach((button) => button.addEventListener('click', () => {
      chosen = chosen === button.dataset.select ? null : button.dataset.select;
      show(chosen);
    }));
    if (buttons.length) { chosen = 'gcipl'; show(chosen); }
  });

  /* Research figure: emphasise the row that the text beside it describes. */
  const figure = document.querySelector('[data-evidence]');
  if (figure && 'IntersectionObserver' in window && matchMedia('(min-width: 961px)').matches) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => { if (entry.isIntersecting) figure.dataset.stage = entry.target.dataset.step; });
    }, { rootMargin: '-35% 0px -60% 0px' });
    document.querySelectorAll('[data-step]').forEach((step) => observer.observe(step));
  }

  /* Publication filters. A link such as /publications/?topic=Medical+imaging presets the topic. */
  const filters = document.querySelector('.filters');
  if (filters) {
    const papers = [...document.querySelectorAll('.bibliography .publication')];
    const years = [...document.querySelectorAll('[data-year]')];
    const buttons = [...filters.querySelectorAll('button')];
    const state = { topic: 'all', type: 'all' };
    const apply = () => {
      let visible = 0;
      papers.forEach((paper) => {
        paper.hidden = Object.keys(state).some((key) => state[key] !== 'all' && paper.dataset[key] !== state[key]);
        if (!paper.hidden) visible += 1;
      });
      years.forEach((year) => { year.hidden = !year.querySelector('.publication:not([hidden])'); });
      buttons.forEach((button) => button.setAttribute('aria-pressed', String(state[button.dataset.filter] === button.dataset.value)));
      filters.querySelector('.filter-status').textContent = `Showing ${visible} of ${papers.length}`;
      document.querySelector('.filter-empty').hidden = visible !== 0;
    };
    buttons.forEach((button) => button.addEventListener('click', () => { state[button.dataset.filter] = button.dataset.value; apply(); }));
    const wanted = new URLSearchParams(location.search).get('topic');
    const preset = buttons.some((button) => button.dataset.filter === 'topic' && button.dataset.value === wanted);
    if (preset) state.topic = wanted;
    filters.hidden = false;
    apply();
    if (preset) document.getElementById('all').scrollIntoView();
  }

  /* Citation count: use a newer verified record if one is available, else keep the dated snapshot. */
  const stats = document.querySelector('[data-scholar-stats]');
  if (!stats || typeof fetch !== 'function') return;
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 5000);
  fetch(stats.dataset.statsUrl, { signal: controller.signal, cache: 'no-cache' })
    .then((response) => { if (!response.ok) throw new Error('Citation data unavailable'); return response.json(); })
    .then((data) => {
      if (data.scholar_id !== stats.dataset.scholarId || data.source !== 'Google Scholar' || !Number.isSafeInteger(data.citedby) || data.citedby < 0) return;
      const updated = new Date(data.updated);
      if (!Number.isFinite(updated.getTime()) || updated > new Date(Date.now() + 86400000) || updated <= new Date(stats.dataset.snapshotDate)) return;
      stats.querySelector('[data-citation-count]').textContent = data.citedby.toLocaleString('en-GB');
      stats.querySelector('[data-citation-date]').textContent = updated.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
    })
    .catch(() => { /* The dated snapshot stays in place. */ })
    .finally(() => clearTimeout(timeout));
})();
