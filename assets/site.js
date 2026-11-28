// Iconic 21868 site script
(function () {
  var root = document.documentElement;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) root.classList.add('reduce');

  // Mobile menu
  var btn = document.querySelector('.menu-btn');
  var nav = document.querySelector('.nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.textContent = open ? 'Close' : 'Menu';
    });
  }

  // Header state and scroll progress
  var head = document.querySelector('.site-head');
  var bar = document.querySelector('.progress i');
  var ticking = false;
  function onScroll() {
    var y = window.scrollY || 0;
    if (head) head.classList.toggle('scrolled', y > 12);
    if (bar) {
      var max = document.documentElement.scrollHeight - window.innerHeight;
      bar.style.transform = 'scaleX(' + (max > 0 ? Math.min(1, y / max) : 0) + ')';
    }
    ticking = false;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  }, { passive: true });
  onScroll();

  // Logo draw-in lengths
  document.querySelectorAll('.draw path').forEach(function (p) {
    try { p.style.setProperty('--len', Math.ceil(p.getTotalLength())); } catch (e) {}
  });

  // Scroll reveals with sibling stagger
  var revealSel = [
    '.section-head', '.ledger li', '.split > *', '.sub-card', '.photo-row figure', '.captain',
    '.subteam', '.interns', '.mentor', '.goals li', '.iters li', '.spec', '.event', '.tier',
    '.alloc li', '.faq details', '.gallery a', '.timeline li', '.contact-card', '.wide-fig',
    '.phases li', '.speakers li', '.tabs', '.funding', '.cta-band > *', '.spec-table tr'
  ].join(',');
  var targets = Array.prototype.slice.call(document.querySelectorAll(revealSel));
  targets.forEach(function (el) {
    var i = 0, s = el;
    while ((s = s.previousElementSibling)) { if (s.matches && s.matches(revealSel)) i++; }
    el.style.setProperty('--d', Math.min(i, 6) * 80 + 'ms');
    el.classList.add('rv');
  });
  var imgs = Array.prototype.slice.call(document.querySelectorAll('[data-img-reveal]'));
  var groups = Array.prototype.slice.call(document.querySelectorAll('.timeline, .iters, .alloc, .evo'));

  // Count-up numbers with a color sweep
  var nums = Array.prototype.slice.call(document.querySelectorAll('.ledger b, .event-media.stats b, .reach b'));
  function countUp(el) {
    if (el.dataset.done) return;
    el.dataset.done = '1';
    var text = el.textContent.trim();
    var m = text.match(/^([^0-9]*)([0-9][0-9,]*)(.*)$/);
    if (!m || reduce) { el.classList.add('swept'); return; }
    var pre = m[1], target = parseInt(m[2].replace(/,/g, ''), 10), suf = m[3];
    var useComma = m[2].indexOf(',') > -1 || target >= 1000;
    var start = null, dur = Math.min(1600, 700 + target / 4);
    el.style.minWidth = el.offsetWidth + 'px';
    function fmt(n) { return useComma ? n.toLocaleString('en-US') : String(n); }
    function step(t) {
      if (!start) start = t;
      var p = Math.min(1, (t - start) / dur);
      var e = 1 - Math.pow(1 - p, 3);
      el.textContent = pre + fmt(Math.round(target * e)) + suf;
      if (p < 1) requestAnimationFrame(step);
      else { el.textContent = text; el.classList.add('swept'); }
    }
    el.textContent = pre + '0' + suf;
    requestAnimationFrame(step);
  }

  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target;
        el.classList.add('in');
        if (nums.indexOf(el) > -1) countUp(el);
        io.unobserve(el);
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
    targets.concat(imgs, groups, nums).forEach(function (el) { io.observe(el); });
  } else {
    targets.concat(imgs, groups).forEach(function (el) { el.classList.add('in'); });
    nums.forEach(function (el) { el.classList.add('swept'); });
  }

  // Tabs
  document.querySelectorAll('[data-tabs]').forEach(function (wrap) {
    var tabs = Array.prototype.slice.call(wrap.querySelectorAll('[role="tab"]'));
    function select(tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        t.tabIndex = on ? 0 : -1;
        var panel = document.getElementById(t.getAttribute('aria-controls'));
        if (panel) {
          panel.hidden = !on;
          if (on) { panel.classList.remove('show'); void panel.offsetWidth; panel.classList.add('show'); }
        }
      });
      if (focus) tab.focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(t, false); });
      t.addEventListener('keydown', function (e) {
        var n = null;
        if (e.key === 'ArrowRight') n = tabs[(i + 1) % tabs.length];
        if (e.key === 'ArrowLeft') n = tabs[(i - 1 + tabs.length) % tabs.length];
        if (e.key === 'Home') n = tabs[0];
        if (e.key === 'End') n = tabs[tabs.length - 1];
        if (n) { e.preventDefault(); select(n, true); }
      });
    });
  });

  // Copy email buttons
  document.querySelectorAll('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var val = b.getAttribute('data-copy');
      function done(ok) {
        b.textContent = ok ? 'Copied' : 'Press Ctrl+C to copy';
        b.classList.toggle('ok', ok);
        setTimeout(function () { b.textContent = 'Copy email'; b.classList.remove('ok'); }, 2200);
      }
      try {
        navigator.clipboard.writeText(val).then(function () { done(true); }, function () { done(false); });
      } catch (e) { done(false); }
    });
  });

  // Marquee pauses when offscreen to save battery
  var mq = document.querySelector('.marquee');
  if (mq && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (en) {
      mq.classList.toggle('paused', !en[0].isIntersecting);
    }).observe(mq);
  }

  // Lightbox for photo galleries
  var links = Array.prototype.slice.call(document.querySelectorAll('[data-lightbox]'));
  if (!links.length) return;
  var box = document.createElement('div');
  box.className = 'lightbox';
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-modal', 'true');
  box.setAttribute('aria-label', 'Photo viewer');
  box.innerHTML = '<button class="lb-close" type="button">Close</button>' +
    '<button class="lb-prev" type="button">Previous</button>' +
    '<figure class="lb-fig"><img alt=""><figcaption></figcaption></figure>' +
    '<button class="lb-next" type="button">Next</button>' +
    '<span class="lb-count" aria-live="polite"></span>';
  document.body.appendChild(box);
  var img = box.querySelector('img');
  var cap = box.querySelector('figcaption');
  var count = box.querySelector('.lb-count');
  var fig = box.querySelector('.lb-fig');
  var idx = 0, last = null;

  function show(i) {
    idx = (i + links.length) % links.length;
    var a = links[idx];
    fig.classList.remove('swap'); void fig.offsetWidth; fig.classList.add('swap');
    img.src = a.getAttribute('href');
    var t = a.querySelector('img');
    img.alt = t ? t.alt : '';
    cap.textContent = a.getAttribute('data-caption') || img.alt;
    count.textContent = (idx + 1) + ' of ' + links.length;
  }
  function open(i) {
    last = document.activeElement; show(i);
    box.classList.remove('closing'); box.classList.add('open');
    document.body.style.overflow = 'hidden';
    box.querySelector('.lb-close').focus();
  }
  function close() {
    box.classList.add('closing');
    setTimeout(function () { box.classList.remove('open', 'closing'); }, reduce ? 0 : 200);
    document.body.style.overflow = '';
    if (last) last.focus();
  }
  links.forEach(function (a, i) {
    a.addEventListener('click', function (e) { e.preventDefault(); open(i); });
  });
  box.querySelector('.lb-close').addEventListener('click', close);
  box.querySelector('.lb-prev').addEventListener('click', function () { show(idx - 1); });
  box.querySelector('.lb-next').addEventListener('click', function () { show(idx + 1); });
  box.addEventListener('click', function (e) { if (e.target === box) close(); });
  document.addEventListener('keydown', function (e) {
    if (!box.classList.contains('open')) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') show(idx - 1);
    if (e.key === 'ArrowRight') show(idx + 1);
    if (e.key === 'Tab') {
      var f = box.querySelectorAll('button');
      var first = f[0], lastB = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); lastB.focus(); }
      else if (!e.shiftKey && document.activeElement === lastB) { e.preventDefault(); first.focus(); }
    }
  });
})();
