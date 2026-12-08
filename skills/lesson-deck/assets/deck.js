(() => {
  const slides = [...document.querySelectorAll('.slide')];
  const entries = [...document.querySelectorAll('[data-go]')];
  const preview = document.querySelector('#preview');
  const rail = document.querySelector('#contents');
  const contentsButton = document.querySelector('#toggle-contents');
  const position = document.querySelector('#position');
  const tab = document.querySelector('#file-tab');
  const previous = document.querySelector('#previous');
  const next = document.querySelector('#next');
  const notes = document.querySelector('#notes');
  const notesButton = document.querySelector('#toggle-notes');
  const narrow = matchMedia('(max-width: 720px), (max-height: 560px)');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const key = 'lesson-deck:' + document.body.dataset.deckKey;
  const editables = [...document.querySelectorAll('[data-editable]')];
  const original = editables.map(element => element.textContent);
  const ko = document.documentElement.lang === 'ko';
  let current = 1;
  let editing = false;
  let notesOpen = false;

  function read(suffix) {
    try { return JSON.parse(localStorage.getItem(key + suffix)); }
    catch { return null; }
  }

  function save(suffix, value) {
    try { localStorage.setItem(key + suffix, JSON.stringify(value)); }
    catch { /* Keep the current view usable when browser storage is blocked. */ }
  }

  const corrections = read(':edits');
  if (Array.isArray(corrections)) {
    editables.forEach((element, index) => {
      if (typeof corrections[index] === 'string') element.textContent = corrections[index];
    });
  }

  function setContents(open) {
    rail.hidden = !open;
    contentsButton.setAttribute('aria-expanded', String(open));
    document.body.classList.toggle('contents-hidden', !open);
  }

  function updateNotes(slide) {
    if (!notes) return;
    const note = slide.querySelector('.presenter-note');
    notes.textContent = note?.content.textContent ?? '';
    notes.hidden = !notesOpen || !note;
    notesButton.setAttribute('aria-pressed', String(!notes.hidden));
  }

  function show(value, focus = false) {
    current = Math.max(1, Math.min(slides.length, value));
    slides.forEach((slide, index) => { slide.hidden = index + 1 !== current; });
    entries.forEach((entry, index) => {
      if (index + 1 === current) entry.setAttribute('aria-current', 'page');
      else entry.removeAttribute('aria-current');
    });
    const entry = entries[current - 1];
    const slide = slides[current - 1];
    entry.closest('details').open = true;
    if (!rail.hidden) {
      const top = entry.getBoundingClientRect().top - rail.getBoundingClientRect().top;
      if (top < 0 || top + entry.offsetHeight > rail.clientHeight) {
        rail.scrollTop += top - rail.clientHeight / 2;
      }
    }
    position.textContent = current + ' / ' + slides.length;
    tab.textContent = slide.dataset.file;
    previous.disabled = current === 1;
    next.disabled = current === slides.length;
    preview.scrollTop = 0;
    updateNotes(slide);
    if (focus) slide.querySelector('h1').focus({preventScroll: true});
    save(':position', current);
    try { history.replaceState(null, '', '#' + current); }
    catch { /* Storage still preserves the position if the URL cannot be changed. */ }
  }

  function locationSlide(fallback) {
    const value = /^#\d+$/.test(location.hash) ? Number(location.hash.slice(1)) : fallback;
    return Number.isInteger(value) && value >= 1 && value <= slides.length ? value : 1;
  }

  function toggleEditing() {
    editing = !editing;
    for (const element of editables) {
      if (editing) element.setAttribute('contenteditable', 'plaintext-only');
      else element.removeAttribute('contenteditable');
    }
    if (!editing) {
      save(':edits', editables.map((element, index) => (
        element.textContent === original[index] ? null : element.textContent
      )));
    }
  }

  contentsButton.addEventListener('click', () => setContents(rail.hidden));
  narrow.addEventListener('change', () => setContents(!narrow.matches));
  entries.forEach(entry => entry.addEventListener('click', () => {
    if (narrow.matches) setContents(false);
    show(Number(entry.dataset.go), true);
  }));
  previous.addEventListener('click', () => show(current - 1, true));
  next.addEventListener('click', () => show(current + 1, true));
  if (notesButton) notesButton.addEventListener('click', () => {
    notesOpen = !notesOpen || notes.hidden;
    updateNotes(slides[current - 1]);
  });
  addEventListener('hashchange', () => show(locationSlide(current)));

  const canvas = document.querySelector('#laser');
  const pen = canvas.getContext('2d');
  let drawing = false;
  let timer;

  function clearLaser() {
    clearTimeout(timer);
    pen.clearRect(0, 0, canvas.width, canvas.height);
  }

  function setLaser(active) {
    drawing = false;
    clearLaser();
    canvas.hidden = !active;
    canvas.width = innerWidth;
    canvas.height = innerHeight;
    pen.strokeStyle = '#ff747c';
    pen.lineWidth = 4;
    pen.lineCap = 'round';
  }

  canvas.addEventListener('pointerdown', event => {
    if (!event.isPrimary || event.button !== 0) return;
    drawing = true;
    canvas.setPointerCapture(event.pointerId);
    pen.beginPath();
    pen.moveTo(event.clientX, event.clientY);
  });
  canvas.addEventListener('pointermove', event => {
    if (!drawing || !event.isPrimary) return;
    pen.lineTo(event.clientX, event.clientY);
    pen.stroke();
    clearTimeout(timer);
    if (!reduced.matches) timer = setTimeout(clearLaser, 2600);
  });
  canvas.addEventListener('lostpointercapture', () => { drawing = false; });
  addEventListener('resize', () => { if (!canvas.hidden) setLaser(true); });

  document.querySelectorAll('[data-copy]').forEach(button => {
    if (!navigator.clipboard?.writeText) return;
    const label = ko ? '복사' : 'Copy';
    button.hidden = false;
    button.textContent = label;
    button.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(button.closest('figure').querySelector('code').textContent);
        button.textContent = ko ? '복사됨' : 'Copied';
      } catch {
        button.textContent = ko ? '직접 선택해 복사' : 'Select code to copy';
      }
      setTimeout(() => { button.textContent = label; }, 1700);
    });
  });

  addEventListener('keydown', event => {
    if (event.defaultPrevented || event.isComposing || event.ctrlKey || event.metaKey || event.altKey) return;
    const char = event.key.toLowerCase();
    if (char === 'escape') {
      if (!canvas.hidden) setLaser(false);
      else if (editing) toggleEditing();
      else if (notes && !notes.hidden) notesButton.click();
      else if (narrow.matches && !rail.hidden) {
        setContents(false);
        contentsButton.focus();
      }
      return;
    }
    if (event.target.closest?.('input,textarea,select,[contenteditable],pre,.table-wrap')) return;
    if (char === ' ' && event.target.closest?.('button,a,summary')) return;
    if (['arrowright', 'arrowdown', 'pagedown', ' '].includes(char)) show(current + 1, true);
    else if (['arrowleft', 'arrowup', 'pageup'].includes(char)) show(current - 1, true);
    else if (char === 'home') show(1, true);
    else if (char === 'end') show(slides.length, true);
    else if (char === 'e') toggleEditing();
    else if (char === 'l') setLaser(canvas.hidden);
    else if (char === 'c') clearLaser();
    else if (char === 'n' && notesButton) notesButton.click();
    else return;
    event.preventDefault();
  });

  setContents(!narrow.matches);
  show(locationSlide(read(':position')));
})();
