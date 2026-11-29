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
  var bar = (window.CSS && CSS.supports('animation-timeline: scroll()')) ? null : document.querySelector('.progress i');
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
  var vh0 = window.innerHeight;
  // Content already on screen at load shows right away, only content below the fold animates in
  var targets = Array.prototype.slice.call(document.querySelectorAll(revealSel)).filter(function (el) {
    return el.getBoundingClientRect().top > vh0 * 0.92;
  });
  targets.forEach(function (el) {
    var i = 0, s = el;
    while ((s = s.previousElementSibling)) { if (s.matches && s.matches(revealSel)) i++; }
    el.style.setProperty('--d', Math.min(i, 6) * 80 + 'ms');
    el.classList.add('rv');
  });
  var imgs = Array.prototype.slice.call(document.querySelectorAll('[data-img-reveal]'));
  var groups = Array.prototype.slice.call(document.querySelectorAll('.timeline, .iters, .alloc, .evo, .chart'));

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
    // Safety net: anything already scrolled past is revealed, even if a fast fling skipped the observer
    var pending = targets.concat(imgs, groups, nums), sweepQueued = false;
    function sweep() {
      sweepQueued = false;
      var vh = window.innerHeight;
      pending = pending.filter(function (el) {
        if (el.getBoundingClientRect().top < vh) {
          el.classList.add('in');
          if (nums.indexOf(el) > -1) countUp(el);
          io.unobserve(el);
          return false;
        }
        return true;
      });
      if (!pending.length) window.removeEventListener('scroll', queueSweep);
    }
    function queueSweep() { if (!sweepQueued) { sweepQueued = true; setTimeout(sweep, 160); } }
    window.addEventListener('scroll', queueSweep, { passive: true });
    window.addEventListener('load', function () { setTimeout(sweep, 400); });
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
      t.addEventListener('click', function () { if (document.startViewTransition && !reduce) document.startViewTransition(function () { select(t, false); }); else select(t, false); });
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

  // Wipe-reveal photos start loading well before they reach the screen
  if ('IntersectionObserver' in window) {
    var pio = new IntersectionObserver(function (en) {
      en.forEach(function (e) { if (e.isIntersecting) { e.target.querySelectorAll('img[loading="lazy"]').forEach(function (i) { i.loading = 'eager'; }); pio.unobserve(e.target); } });
    }, { rootMargin: '900px 0px' });
    document.querySelectorAll('[data-img-reveal], .story__stage').forEach(function (el) { pio.observe(el); });
  }

  // Marquee photos load just before they scroll into view
  var mqImgs = document.querySelectorAll('.marquee img');
  if (mqImgs.length && 'IntersectionObserver' in window) {
    var mio = new IntersectionObserver(function (en) {
      if (en[0].isIntersecting) { mqImgs.forEach(function (i) { i.loading = 'eager'; }); mio.disconnect(); }
    }, { rootMargin: '600px 0px' });
    mio.observe(document.querySelector('.marquee'));
  }

  // Marquee pauses when offscreen to save battery
  var mq = document.querySelector('.marquee');
  if (mq && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (en) {
      mq.classList.toggle('paused', !en[0].isIntersecting);
    }).observe(mq);
  }

  // ---------- Split-text hero headline ----------
  var h1 = document.querySelector('.hero h1');
  if (h1 && !reduce) {
    var words = h1.textContent.trim().split(/\s+/);
    h1.setAttribute('aria-label', h1.textContent.trim());
    h1.innerHTML = words.map(function (w, i) {
      return '<span class="w" aria-hidden="true" style="--i:' + i + '">' + w + '</span>';
    }).join(' ');
    h1.classList.add('words');
  }

  // ---------- Compare slider ----------
  document.querySelectorAll('[data-compare]').forEach(function (c) {
    var r = c.querySelector('input[type="range"]');
    function set() { c.style.setProperty('--pos', r.value + '%'); }
    r.addEventListener('input', set); set();
  });

  // ---------- Build story ----------
  var story = document.querySelector('.story');
  if (story && 'IntersectionObserver' in window) {
    var frames = story.querySelectorAll('.story__frame');
    var steps = Array.prototype.slice.call(story.querySelectorAll('.story__step'));
    var rail = story.querySelector('.story__rail i');
    function activate(i) {
      frames.forEach(function (f) { f.classList.toggle('on', +f.dataset.frame === i); });
      steps.forEach(function (s) { s.classList.toggle('on', +s.dataset.step === i); });
      if (rail) rail.style.transform = 'scaleY(' + ((i + 1) / steps.length) + ')';
    }
    var sio = new IntersectionObserver(function (en) {
      en.forEach(function (e) { if (e.isIntersecting) activate(+e.target.dataset.step); });
    }, { rootMargin: '-45% 0px -45% 0px' });
    steps.forEach(function (s) { sio.observe(s); });
    activate(0);
  }

  // ---------- Launcher diagram plays when visible ----------
  document.querySelectorAll('[data-diagram]').forEach(function (d) {
    if (reduce || !('IntersectionObserver' in window)) return;
    new IntersectionObserver(function (en) {
      d.classList.toggle('play', en[0].isIntersecting);
    }, { threshold: 0.35 }).observe(d);
  });

  // ---------- Marquee pause control ----------
  var mt = document.querySelector('.marquee-toggle');
  if (mt) mt.addEventListener('click', function () {
    var on = mt.getAttribute('aria-pressed') !== 'true';
    mt.setAttribute('aria-pressed', on ? 'true' : 'false');
    mt.textContent = on ? 'Play photos' : 'Pause photos';
    document.querySelector('.marquee').classList.toggle('held', on);
  });

  // ---------- Spotlight hover on cards ----------
  if (window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    document.querySelectorAll('.sub-card, .tier, .phases li, .award, .mentor, .speakers li, .contact-card').forEach(function (el) {
      el.classList.add('spot');
      el.addEventListener('pointermove', function (e) {
        var r = el.getBoundingClientRect();
        el.style.setProperty('--x', (e.clientX - r.left) + 'px');
        el.style.setProperty('--y', (e.clientY - r.top) + 'px');
      });
    });
  }

  // ---------- Live FTCScout stats ----------
  var live = document.querySelectorAll('[data-live]');
  if (live.length && window.fetch) {
    var SEASON = live[0].getAttribute('data-season') || '2026', KEY = 'iconic-live-' + SEASON, cached = null;
    try { cached = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) {}
    function ord(n) { var s = ['th', 'st', 'nd', 'rd'], v = n % 100; return n + (s[(v - 20) % 10] || s[v] || s[0]); }
    function paint(d) {
      live.forEach(function (sec) {
        function put(k, v) { var el = sec.querySelector('[data-k="' + k + '"]'); if (el && v != null) { el.textContent = v; el.dataset.done = ''; } }
        put('events', String(d.events)); put('record', d.record); put('rank', d.rank); put('avg', d.avg);
        var u = sec.querySelector('[data-k="updated"]');
        if (u) u.textContent = 'Updated ' + new Date(d.t).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' }) + '.';
      });
    }
    function summarize(list) {
      var played = list.filter(function (e) { return e.stats && e.stats.qualMatchesPlayed; });
      if (!played.length) return null;
      var w = 0, l = 0, t = 0, best = 999, avg = 0;
      played.forEach(function (e) {
        var s = e.stats; w += s.wins; l += s.losses; t += s.ties;
        if (s.rank && s.rank < best) best = s.rank;
        var a = s.avg && s.avg.totalPointsNp; if (a > avg) avg = a;
      });
      return { events: played.length, record: w + '-' + l + (t ? '-' + t : ''), rank: best < 999 ? ord(best) : 'n/a', avg: (Math.round(avg * 10) / 10).toString(), t: Date.now() };
    }
    if (cached && Date.now() - cached.t < 3600000) paint(cached);
    else fetch('https://api.ftcscout.org/rest/v1/teams/21868/events/' + SEASON)
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (list) {
        var d = list && summarize(list);
        if (d) { paint(d); try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {} }
      })
      .catch(function () {});
  }

  // ---------- Next event countdown ----------
  document.querySelectorAll('[data-next]').forEach(function (el) {
    var p = el.getAttribute('data-next').split('-');
    var day = new Date(+p[0], +p[1] - 1, +p[2]);
    var now = new Date(); now.setHours(0, 0, 0, 0);
    var days = Math.round((day - now) / 86400000);
    var c = el.querySelector('[data-count]');
    if (days < 0) { el.hidden = true; return; }
    if (c) c.textContent = days === 0 ? 'today' : days === 1 ? 'tomorrow' : 'in ' + days + ' days';
  });

  // ---------- Search palette ----------
  var pal = document.querySelector('.palette');
  var openers = document.querySelectorAll('[data-search]');
  if (pal && pal.showModal) {
    var input = pal.querySelector('input'), list = pal.querySelector('.palette__list');
    var index = null, sel = 0, items = [];
    function load() {
      if (index) return Promise.resolve(index);
      return fetch('assets/search.json').then(function (r) { return r.json(); }).then(function (j) { index = j; return j; });
    }
    function esc(s) { return s.replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
    function render() {
      var q = input.value.trim().toLowerCase();
      items = (index || []).filter(function (it) {
        return !q || (it.t + ' ' + it.k + ' ' + it.g).toLowerCase().indexOf(q) > -1;
      }).slice(0, 8);
      sel = 0;
      list.innerHTML = items.length ? items.map(function (it, i) {
        return '<li role="option" id="po' + i + '" aria-selected="' + (i === 0) + '"><a href="' + esc(it.u) + '"><b>' + esc(it.t) + '</b><span>' + esc(it.g) + '</span></a></li>';
      }).join('') : '<li class="empty">No matches. Try a name, an event or a robot part.</li>';
    }
    function move(d) {
      if (!items.length) return;
      sel = (sel + d + items.length) % items.length;
      list.querySelectorAll('[role="option"]').forEach(function (li, i) { li.setAttribute('aria-selected', i === sel); });
      var cur = list.querySelector('#po' + sel); if (cur) cur.scrollIntoView({ block: 'nearest' });
    }
    function openPal() { load().then(function () { render(); }); input.value = ''; pal.showModal(); input.focus(); }
    openers.forEach(function (o) { o.addEventListener('click', openPal); });
    document.addEventListener('keydown', function (e) {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); pal.open ? pal.close() : openPal(); }
    });
    input.addEventListener('input', render);
    input.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') { e.preventDefault(); move(1); }
      if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
      if (e.key === 'Enter' && items[sel]) { e.preventDefault(); pal.close(); location.href = items[sel].u; }
    });
    list.addEventListener('click', function (e) { if (e.target.closest('a')) pal.close(); });
    pal.addEventListener('click', function (e) { if (e.target === pal) pal.close(); });
  } else {
    openers.forEach(function (o) { o.hidden = true; });
  }

  // ---------- Easter egg: type 21868 ----------
  var typed = '';
  document.addEventListener('keydown', function (e) {
    if (reduce || /input|textarea/i.test((e.target.tagName || ''))) return;
    typed = (typed + e.key).slice(-5);
    if (typed === '21868') nutBurst();
  });
  function nutBurst() {
    var layer = document.createElement('div');
    layer.className = 'nuts'; layer.setAttribute('aria-hidden', 'true');
    for (var i = 0; i < 28; i++) {
      var n = document.createElement('i');
      n.style.left = (Math.random() * 100) + 'vw';
      n.style.setProperty('--dx', (Math.random() * 40 - 20) + 'vw');
      n.style.setProperty('--r', (Math.random() * 720 - 360) + 'deg');
      n.style.animationDelay = (Math.random() * 0.5) + 's';
      n.style.setProperty('--c', ['#e0336f', '#f06a55', '#f39343', '#f5b841', '#1b1d22'][i % 5]);
      layer.appendChild(n);
    }
    document.body.appendChild(layer);
    setTimeout(function () { layer.remove(); }, 3200);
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
