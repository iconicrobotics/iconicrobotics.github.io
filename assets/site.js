// Iconic 21868 site script
(function () {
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

  // Logo draw-in lengths
  document.querySelectorAll('.draw path').forEach(function (p) {
    try { p.style.setProperty('--len', Math.ceil(p.getTotalLength())); } catch (e) {}
  });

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
    '<img alt=""><p></p>' +
    '<button class="lb-next" type="button">Next</button>';
  document.body.appendChild(box);
  var img = box.querySelector('img');
  var cap = box.querySelector('p');
  var idx = 0, last = null;

  function show(i) {
    idx = (i + links.length) % links.length;
    var a = links[idx];
    img.src = a.getAttribute('href');
    var t = a.querySelector('img');
    img.alt = t ? t.alt : '';
    cap.textContent = a.getAttribute('data-caption') || img.alt;
  }
  function open(i) { last = document.activeElement; show(i); box.classList.add('open'); box.querySelector('.lb-close').focus(); }
  function close() { box.classList.remove('open'); if (last) last.focus(); }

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
  });
})();
