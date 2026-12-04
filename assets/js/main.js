(function () {
  var btn = document.querySelector('.menu-btn');
  var nav = document.getElementById('nav');
  function setMenu(open) {
    btn.setAttribute('aria-expanded', open);
    nav.classList.toggle('open', open);
    document.body.style.overflow = open ? 'hidden' : '';
  }
  if (btn && nav) {
    btn.addEventListener('click', function () { setMenu(btn.getAttribute('aria-expanded') !== 'true'); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) { setMenu(false); btn.focus(); }
    });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
    window.matchMedia('(min-width:821px)').addEventListener('change', function () { setMenu(false); });
  }

  // Scroll reveal
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { threshold: 0.12 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('in'); });
  }

  // Shop category filter
  var chips = document.querySelectorAll('.chip');
  if (chips.length) {
    var cards = document.querySelectorAll('#grid .card');
    var empty = document.getElementById('empty');
    chips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        var f = chip.dataset.filter, shown = 0;
        chips.forEach(function (c) { c.setAttribute('aria-pressed', c === chip); });
        cards.forEach(function (card) {
          var ok = f === 'all' || card.dataset.category === f;
          card.hidden = !ok; if (ok) shown++;
        });
        empty.hidden = shown > 0;
      });
    });
  }

  // Carousels: swipe/scroll-snap, arrows, dots, auto-slide (paused on hover/focus/touch, off for reduced motion)
  var reduce = window.matchMedia('(prefers-reduced-motion:reduce)').matches;
  document.querySelectorAll('.carousel').forEach(function (car) {
    var track = car.querySelector('.track'), slides = track.children, n = slides.length;
    var dots = car.querySelectorAll('.dot'), pauseBtn = car.querySelector('.pause');
    var timer = null, userPaused = reduce, hold = false;
    function idx() { return Math.round(track.scrollLeft / track.clientWidth); }
    function go(i) {
      i = (i + n) % n;
      track.scrollTo({ left: i * track.clientWidth, behavior: reduce ? 'auto' : 'smooth' });
    }
    function mark() { var c = idx(); dots.forEach(function (d, k) { d.setAttribute('aria-current', k === c); }); }
    function stop() { clearInterval(timer); timer = null; }
    function start() { stop(); if (!userPaused && !hold && n > 1) timer = setInterval(function () { go(idx() + 1); }, 4000); }
    track.addEventListener('scroll', function () { window.requestAnimationFrame(mark); }, { passive: true });
    car.querySelector('.prev').addEventListener('click', function () { go(idx() - 1); });
    car.querySelector('.next').addEventListener('click', function () { go(idx() + 1); });
    dots.forEach(function (d, k) { d.addEventListener('click', function () { go(k); }); });
    track.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') { e.preventDefault(); go(idx() - 1); }
      if (e.key === 'ArrowRight') { e.preventDefault(); go(idx() + 1); }
    });
    ['mouseenter', 'focusin', 'touchstart'].forEach(function (ev) { car.addEventListener(ev, function () { hold = true; stop(); }, { passive: true }); });
    ['mouseleave', 'focusout', 'touchend'].forEach(function (ev) { car.addEventListener(ev, function () { hold = false; start(); }, { passive: true }); });
    pauseBtn.setAttribute('aria-pressed', userPaused);
    pauseBtn.addEventListener('click', function () {
      userPaused = !userPaused;
      pauseBtn.setAttribute('aria-pressed', userPaused);
      pauseBtn.setAttribute('aria-label', userPaused ? 'Resume automatic sliding' : 'Pause automatic sliding');
      pauseBtn.innerHTML = userPaused ? '&#9654;' : '&#10074;&#10074;';
      start();
    });
    if (reduce) pauseBtn.innerHTML = '&#9654;';
    window.addEventListener('resize', function () { go(idx()); });
    mark(); start();
  });

  // Review lightbox
  document.querySelectorAll('.reviews').forEach(function (box) {
    var dlg = box.querySelector('.lightbox'); if (!dlg || !dlg.showModal) return;
    var opens = Array.prototype.slice.call(box.querySelectorAll('.rv-open'));
    var img = dlg.querySelector('img'), cap = dlg.querySelector('figcaption'), cur = 0, from = null;
    function show(i) {
      cur = (i + opens.length) % opens.length;
      img.src = opens[cur].dataset.full; img.alt = opens[cur].dataset.alt; cap.textContent = opens[cur].dataset.alt;
    }
    opens.forEach(function (b, i) {
      b.addEventListener('click', function () { from = b; show(i); dlg.showModal(); document.body.style.overflow = 'hidden'; });
    });
    dlg.querySelector('.lb-close').addEventListener('click', function () { dlg.close(); });
    dlg.querySelector('.lb-prev').addEventListener('click', function () { show(cur - 1); });
    dlg.querySelector('.lb-next').addEventListener('click', function () { show(cur + 1); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg || e.target.tagName === 'FIGURE') dlg.close(); });
    dlg.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') show(cur - 1);
      if (e.key === 'ArrowRight') show(cur + 1);
    });
    dlg.addEventListener('close', function () { document.body.style.overflow = ''; if (from) from.focus(); });
  });
})();
