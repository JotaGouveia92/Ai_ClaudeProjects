/* CAYA — scroll reveal.
   As each block enters the viewport it fades up 24px; siblings follow one after another (70ms apart).
   Large photos also settle from a slight zoom. Nothing above the fold is hidden, and the
   classes are removed once a block has arrived, so hover effects keep working as before. */
(function () {
  if (!('IntersectionObserver' in window)) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const EASE = 'cubic-bezier(.22,1,.36,1)';
  const st = document.createElement('style');
  st.textContent =
    '.sfx{opacity:0;transform:translateY(24px)}' +
    '.sfx.sfx-in{opacity:1;transform:none;transition:opacity 700ms ' + EASE + ',transform 900ms ' + EASE + '}' +
    '.sfx-img{transform:scale(1.06)}' +
    '.sfx-img.sfx-in{transform:none;transition:transform 1400ms ' + EASE + '}';
  document.head.appendChild(st);

  const SEL = 'h2, h3, p, li, img, figure, form, details, a, button, ul, ol, dl, [role="list"]';
  const SKIP = 'header, nav, [aria-hidden="true"], [data-no-sfx]';

  const scroller = el => { for (let p = el.parentElement; p; p = p.parentElement) { const o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll') return p; } return null; };

  function targets(section) {
    const out = [];
    section.querySelectorAll(SEL).forEach(el => {
      const sc = scroller(el);                           // horizontal strips reveal as one block
      if (sc && section.contains(sc)) { if (!out.includes(sc) && !out.some(t => t.contains(sc))) out.push(sc); return; }
      if (el.closest(SKIP)) return;
      if (out.some(t => t.contains(el))) return;        // keep the outermost block only
      const cs = getComputedStyle(el);
      if (cs.position === 'absolute' || cs.position === 'fixed') return;  // hover photos etc.
      if (cs.display === 'inline' && el.tagName !== 'IMG') return;        // inline links in text
      if (el.closest('[style*="animation"]')) return;    // marquee and other running animations
      out.push(el);
    });
    return out;
  }

  function init() {
    const app = document.getElementById('app') || document.body;
    const sections = [...app.querySelectorAll('main section, footer')];
    const vh = window.innerHeight;
    const io = new IntersectionObserver(entries => {
      // reveal in reading order, staggering siblings that arrive together
      const batch = entries.filter(e => e.isIntersecting).map(e => e.target)
        .sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top || a.getBoundingClientRect().left - b.getBoundingClientRect().left);
      batch.forEach((el, i) => {
        io.unobserve(el);
        const delay = Math.min(i, 6) * 70;
        el.style.transitionDelay = delay + 'ms';
        requestAnimationFrame(() => el.classList.add('sfx-in'));
        setTimeout(() => {
          el.classList.remove('sfx', 'sfx-img', 'sfx-in');
          el.style.transitionDelay = '';
        }, delay + 1500);
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });

    sections.forEach(sec => {
      targets(sec).forEach(el => {
        if (el.getBoundingClientRect().top < vh * 0.92) return; // already on screen: leave it be
        el.classList.add('sfx');
        const frame = el.parentElement;
        if (el.tagName === 'IMG' && el.getBoundingClientRect().width > 280 && !el.style.transform &&
            frame && getComputedStyle(frame).overflow === 'hidden') {
          el.classList.remove('sfx');
          el.classList.add('sfx-img');
          // the frame around the photo fades, the photo itself settles from a slight zoom
          if (!frame.classList.contains('sfx')) {
            frame.classList.add('sfx');
            io.observe(frame);
          }
        }
        io.observe(el);
      });
    });
  }

  if (document.readyState === 'complete') setTimeout(init, 50);
  else window.addEventListener('load', () => setTimeout(init, 50));
})();
