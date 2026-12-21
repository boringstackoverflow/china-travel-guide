// Keep the first image in the HTML and fetch the others only on request.
(() => {
  const hero = document.querySelector('[data-carousel]');
  if (!hero) return;
  const slides = Array.from(hero.querySelectorAll('picture[data-place]'));
  const controls = hero.querySelector('.slide-controls');
  const place = hero.querySelector('[data-location]');
  const count = controls.querySelector('[data-count]');
  const number = (value) => String(value).padStart(2, '0');
  let current = 0;
  let requested = 0;

  function present(index) {
    // Ignore earlier images that finished downloading after a newer selection.
    if (index !== requested) return;
    slides[current].classList.remove('active');
    slides[index].classList.add('active');
    current = index;
    place.textContent = slides[index].dataset.place;
    count.textContent = number(index + 1) + ' / ' + number(slides.length);
  }

  function move(direction) {
    const index = (requested + direction + slides.length) % slides.length;
    requested = index;
    const slide = slides[index];
    const image = slide.querySelector('img');
    if (current === index || (image.complete && image.naturalWidth)) {
      present(index);
      return;
    }

    // Leave the current slide and caption visible until its replacement is ready.
    image.onload = () => present(index);
    image.onerror = () => {
      if (requested === index) requested = current;
    };
    if (image.dataset.src && (!image.hasAttribute('src') || image.complete)) {
      slide.querySelectorAll('source[data-srcset]').forEach((source) => {
        source.srcset = source.dataset.srcset;
      });
      image.src = image.dataset.src;
    }
  }

  controls.querySelector('[data-prev]').addEventListener('click', () => move(-1));
  controls.querySelector('[data-next]').addEventListener('click', () => move(1));
  controls.addEventListener('keydown', (event) => {
    if (event.altKey || event.metaKey || event.ctrlKey) return;
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    event.preventDefault();
    move(event.key === 'ArrowRight' ? 1 : -1);
  });

  // Passive touch listeners preserve scrolling and pinch zoom.
  let start;
  hero.addEventListener(
    'touchstart',
    (event) => {
      start = event.touches.length === 1 && !event.target.closest('button, a') ? event.touches[0] : null;
    },
    { passive: true }
  );
  hero.addEventListener(
    'touchend',
    (event) => {
      if (!start) return;
      const end = event.changedTouches[0];
      const dx = end.clientX - start.clientX;
      const dy = end.clientY - start.clientY;
      start = null;
      if (Math.abs(dx) > 48 && Math.abs(dx) > 1.6 * Math.abs(dy)) move(dx < 0 ? 1 : -1);
    },
    { passive: true }
  );
  hero.addEventListener(
    'touchcancel',
    () => {
      start = null;
    },
    { passive: true }
  );

  place.setAttribute('aria-live', 'polite');
  present(0);
  controls.hidden = false;
})();
