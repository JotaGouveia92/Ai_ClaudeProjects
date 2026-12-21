/* CAYA — subtle navbar transition between pages.
   On every page change the green pill glides from the previous tab to the new one,
   and the page content cross-fades softly: the old page fades out, the new one fades in,
   with no jump and no blank flash between them. */
(function () {
  const KEY = 'caya-nav-last';
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const EASE = 'cubic-bezier(.22,1,.36,1)';
  const ACTIVE_FG = '#FFFFFF', IDLE_FG = '#123B1B';
  const fromName = () => { const m = /(?:^|;)caya-nav=([^;]*)/.exec(window.name || ''); return m ? decodeURIComponent(m[1]) : null; };
  const read = () => { let v = null; try { v = sessionStorage.getItem(KEY); } catch (e) {} return v || fromName(); };
  const write = v => {
    try { sessionStorage.setItem(KEY, v); } catch (e) {}
    try { window.name = (window.name || '').replace(/(?:^|;)caya-nav=[^;]*/, '') + ';caya-nav=' + encodeURIComponent(v); } catch (e) {}
  };

  {
    const st = document.createElement('style');
    st.textContent = 'html,body{background:#FBF4E4}' +
      '@keyframes caya-page-in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}' +
      '#app main>*:not(header):not(dc-import){animation:caya-page-in 900ms cubic-bezier(.25,.1,.25,1) both}' +
      '#app main>*:nth-child(n+3){animation-delay:120ms}' +
      '@media (prefers-reduced-motion: reduce){@keyframes caya-page-in{from{opacity:0}to{opacity:1}}}' +
      '#app main>*:not(header):not(dc-import){transition:opacity 380ms ease}' +
      'html.caya-leaving #app main>*:not(header):not(dc-import){opacity:0!important;animation:none}' +
      'html.caya-leaving footer{opacity:0;transition:opacity 380ms ease}' +
      '.caya-nav-link{transition:color 450ms ease, opacity 200ms ease}.caya-nav-link:hover{opacity:.72}' +
      '.caya-nav-link[aria-current="page"]:hover{opacity:1}';
    document.head.appendChild(st);
  }

  function place(pill, link, animate) {
    pill.style.transition = animate && !reduce ? 'transform 700ms ' + EASE + ', width 700ms ' + EASE : 'none';
    pill.style.width = link.offsetWidth + 'px';
    pill.style.transform = 'translateX(' + link.offsetLeft + 'px)';
  }
  function paint(links, active) {
    links.forEach(a => { a.style.color = a === active ? ACTIVE_FG : IDLE_FG; });
  }

  function setup(nav) {
    if (nav.dataset.anim) return;
    nav.dataset.anim = '1';
    const links = Array.from(nav.querySelectorAll('a'));
    if (!links.length) return;
    const active = links.find(a => a.getAttribute('aria-current') === 'page') ||
      links.find(a => /rgb\(18, 59, 27\)|#123b1b/i.test(a.style.background || a.style.backgroundColor));
    if (!active) return;
    const here = active.getAttribute('href');
    if (getComputedStyle(nav).position === 'static') nav.style.position = 'relative';

    const pill = document.createElement('span');
    pill.setAttribute('aria-hidden', 'true');
    pill.style.cssText = 'position:absolute;left:0;top:6px;bottom:6px;border-radius:999px;background:#123B1B;z-index:0;pointer-events:none';
    nav.prepend(pill);
    links.forEach(a => {
      a.classList.add('caya-nav-link');
      a.style.background = 'transparent';
      a.style.position = 'relative';
      a.style.zIndex = '1';
    });
    active.setAttribute('aria-current', 'page');

    const last = read();
    const from = last && last !== here ? links.find(a => a.getAttribute('href') === last) : null;
    const go = fn => requestAnimationFrame(() => requestAnimationFrame(fn));
    if (from && !reduce) {
      // arrived from another tab: glide from it
      place(pill, from, false);
      paint(links, from);
      go(() => { place(pill, active, true); paint(links, active); });
    } else {
      // first visit or same tab: the pill settles in softly
      place(pill, active, false);
      paint(links, active);
      pill.style.opacity = '0';
      pill.style.transform += ' scale(.82)';
      go(() => {
        pill.style.transition = 'opacity 420ms ease, transform 560ms ' + EASE;
        pill.style.opacity = '1';
        pill.style.transform = 'translateX(' + active.offsetLeft + 'px)';
      });
    }
    write(here);

    // on click, start the glide right away, then open the page
    let leaving = false;
    links.forEach(a => a.addEventListener('click', e => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0 || a === active) return;
      e.preventDefault();
      leaving = true;
      write(a.getAttribute('href'));
      place(pill, a, true);
      paint(links, a);
      leave(a.href);
    }));
    new ResizeObserver(() => { if (!leaving) place(pill, active, false); }).observe(nav);
  }

  // every move to another page of the site fades the current page out first
  function leave(href) {
    if (reduce) { location.href = href; return; }
    document.documentElement.classList.add('caya-leaving');
    setTimeout(() => { location.href = href; }, 400);
  }
  document.addEventListener('click', e => {
    const a = e.target.closest && e.target.closest('a[href]');
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
    if (a.target && a.target !== '_self') return;
    const url = new URL(a.href, location.href);
    if (url.origin !== location.origin || !/\.html$|\/$/.test(url.pathname)) return;
    if (url.pathname === location.pathname) return;           // same page / anchors
    e.preventDefault();
    leave(url.href);
  });
  // coming back with the browser's back button shows the page again
  window.addEventListener('pageshow', e => { if (e.persisted) document.documentElement.classList.remove('caya-leaving'); });

  function scan() { document.querySelectorAll('nav.c-nav').forEach(setup); }
  scan();
  new MutationObserver(scan).observe(document.body, { childList: true, subtree: true });
})();
