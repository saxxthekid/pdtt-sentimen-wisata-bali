/* Latar slide: berganti antar foto objek wisata (butuh foto di folder img). */
(function () {
  var band = document.querySelector('.band');
  if (!band) return;
  var LIST = [
    ['pantai-kuta', 'Pantai Kuta', 'Badung'],
    ['tanah-lot', 'Tanah Lot', 'Tabanan'],
    ['ubud-monkey-forest', 'Ubud Monkey Forest', 'Gianyar'],
    ['pura-besakih', 'Pura Besakih', 'Karangasem'],
    ['danau-beratan', 'Danau Beratan', 'Tabanan']
  ];
  var ok = {}, pending = LIST.length;
  LIST.forEach(function (it) {
    var im = new Image();
    im.onload = function () { ok[it[0]] = true; done(); };
    im.onerror = done;
    im.src = 'img/' + it[0] + '.jpg';
  });
  function done() {
    if (--pending) return;
    var order = LIST.filter(function (it) { return ok[it[0]]; });
    if (order.length) start(order);
  }
  function start(order) {
    band.classList.add('photo');
    var wrap = document.createElement('div');
    wrap.className = 'slides';
    wrap.setAttribute('aria-hidden', 'true');
    var slides = order.map(function (it) {
      var d = document.createElement('div');
      d.className = 'slide';
      d.style.backgroundImage = 'url(img/' + it[0] + '.jpg)';
      wrap.appendChild(d);
      return d;
    });
    band.insertBefore(wrap, band.firstChild);

    var cap = document.createElement('div');
    cap.className = 'slide-cap';
    var name = document.createElement('span');
    var kab = document.createElement('small');
    var dots = document.createElement('div');
    dots.className = 'dots';
    cap.appendChild(name); cap.appendChild(kab); cap.appendChild(dots);
    band.appendChild(cap);

    var i = 0, timer = null;
    var btns = order.map(function (it, k) {
      var b = document.createElement('button');
      b.type = 'button';
      b.setAttribute('aria-label', 'Tampilkan foto ' + it[1]);
      b.addEventListener('click', function () { show(k); restart(); });
      dots.appendChild(b);
      return b;
    });
    function show(n) {
      slides[i].classList.remove('on');
      i = (n + slides.length) % slides.length;
      slides[i].classList.add('on');
      name.textContent = order[i][1];
      kab.textContent = order[i][2];
      btns.forEach(function (b, k) { b.setAttribute('aria-current', k === i ? 'true' : 'false'); });
    }
    function restart() {
      if (timer) clearInterval(timer);
      if (slides.length > 1 && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
        timer = setInterval(function () { show(i + 1); }, 6000);
      }
    }
    show(0);
    if (slides.length < 2) dots.style.display = 'none';
    restart();
  }
})();
