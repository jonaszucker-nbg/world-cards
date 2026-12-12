/* World Cards – Karten bauen und kippen.
   WorldCards.render(karte)      -> <article class="wc-card"> aus einer Zeile von data/players.json
   WorldCards.enableTilt(el)     -> Karte folgt Maus oder Finger ({ scroll: true }: Seite bleibt mit dem Finger scrollbar)
   WorldCards.setPhoto(el, url, fokus) -> Foto der Karte setzen oder (ohne url) entfernen; fokus z. B. "50% 20%"
   WorldCards.enableGyro()       -> alle kippbaren Karten folgen dem Lagesensor des Handys
   WorldCards.fitTag(el)         -> Gamertag auf die Breite des Namensbands einpassen

   Das Aussehen steckt in css/card.css und hängt an drei Attributen:
   data-edition (Aufbau und Motiv), data-season (Farben), data-rarity (Rang). */
(function () {
  'use strict';

  var RARITY = {
    'Bronze': 'bronze', 'Silber': 'silber', 'Gold': 'gold', 'Platin': 'platin',
    'Diamant': 'diamant', 'Champion': 'champion', 'Grand Champion': 'grandchampion',
    'Supersonic Legend': 'ssl'
  };
  var ROMAN = { s1: 'I', s2: 'II', s3: 'III', s4: 'IV', s5: 'V', s6: 'VI', s7: 'VII', s8: 'VIII' };
  var STARS = { '3v3': 3, '2v2': 2, '1v1': 1 };
  var MAX_TILT = 14; // Grad

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function slug(s) { return String(s == null ? '' : s).toLowerCase().replace(/[^a-z0-9-]/g, ''); }

  function render(card, opts) {
    opts = opts || {};
    var base = opts.base || '';
    var root = el('article', 'wc-card');
    root.dataset.rarity = RARITY[card.seltenheit] || 'bronze';
    root.dataset.edition = slug(card.edition) || 'basis';
    root.dataset.season = slug(card.saison) || '2026';
    if (card.modus) root.dataset.mode = card.modus;
    root.dataset.id = card.id;
    root.setAttribute('aria-label', [card.gamertag, card.editionText || card.edition, card.seltenheit, card.team].join(', '));

    var body = el('div', 'wc-body');
    body.appendChild(el('div', 'wc-plate'));
    var deco = el('div', 'wc-deco');
    // Großes Zeichen im Motiv: bei Legenden die Season als römische Zahl
    deco.dataset.word = ROMAN[root.dataset.season] || card.saisonKurz || '';
    body.appendChild(deco);
    body.appendChild(el('div', 'wc-fx'));

    var win = el('div', 'wc-window');
    var view = el('div', 'wc-view');
    view.appendChild(el('div', 'wc-pitch'));
    if (card.bild) {
      var photo = el('img', 'wc-photo');
      photo.alt = '';
      photo.loading = 'lazy';
      photo.addEventListener('error', function () { photo.remove(); root.classList.remove('has-photo'); });
      photo.src = base + card.bild;
      // Bildausschnitt: wo im Foto das Gesicht sitzt, z. B. "50% 20%"
      if (card.bildFokus) root.style.setProperty('--photo-pos', card.bildFokus);
      view.appendChild(photo);
      root.classList.add('has-photo');
    }
    view.appendChild(el('div', 'wc-grade'));
    view.appendChild(el('div', 'wc-foil'));
    win.appendChild(view);
    body.appendChild(win);

    var mark = el('div', 'wc-mark', card.saisonKurz || '');
    mark.setAttribute('aria-hidden', 'true');
    body.appendChild(mark);
    if (root.dataset.edition === 'weltmeister') {
      var stars = el('div', 'wc-stars');
      stars.setAttribute('aria-hidden', 'true');
      for (var s = 0; s < (STARS[card.modus] || 3); s++) stars.appendChild(el('i'));
      body.appendChild(stars);
    }

    var rarity = el('div', 'wc-rarity');
    var rank = el('span', 'wc-rank');
    rank.setAttribute('aria-hidden', 'true');
    rarity.appendChild(rank);
    rarity.appendChild(el('span', 'wc-rarity-name', card.seltenheit));
    body.appendChild(rarity);

    var origin = el('div', 'wc-origin');
    var flag = el('img', 'wc-flag');
    flag.src = base + 'assets/flags/' + card.nation.toLowerCase() + '.svg';
    flag.alt = card.nation;
    origin.appendChild(flag);
    origin.appendChild(el('span', 'wc-region', card.region));
    body.appendChild(origin);

    var name = el('div', 'wc-name');
    name.appendChild(el('div', 'wc-tag', card.gamertag));
    name.appendChild(el('div', 'wc-team', card.team));
    body.appendChild(name);

    body.appendChild(el('span', 'wc-edition', card.editionText || card.edition));
    body.appendChild(el('span', 'wc-number', card.nummer));

    body.appendChild(el('div', 'wc-glare'));
    root.appendChild(body);
    return root;
  }

  function cssNumber(card, name, fallback) {
    var v = parseFloat(getComputedStyle(card).getPropertyValue(name));
    return isNaN(v) ? fallback : v;
  }

  /* Gamertag einpassen: erst die Schriftbreite, dann notfalls die Größe.
     Größe und Spielraum gibt die Edition vor (--tag-size, --tag-min, --tag-max in card.css). */
  function fitTag(card) {
    var tag = card.querySelector('.wc-tag');
    var box = card.querySelector('.wc-name');
    if (!tag || !box || !box.clientWidth) return;
    var cw = card.clientWidth / 100;
    var room = box.clientWidth - cw * 1.2;
    var size = cssNumber(card, '--tag-size', 17);
    var lo = cssNumber(card, '--tag-min', 50), hi = cssNumber(card, '--tag-max', 150);
    tag.style.fontSize = size + 'cqw';
    tag.style.fontStretch = hi + '%';
    if (tag.offsetWidth > room) {
      var min = lo;
      for (var i = 0; i < 8; i++) {
        var mid = (lo + hi) / 2;
        tag.style.fontStretch = mid + '%';
        if (tag.offsetWidth > room) hi = mid; else lo = mid;
      }
      tag.style.fontStretch = Math.max(min, Math.floor(lo)) + '%';
      if (tag.offsetWidth > room) {
        size = Math.floor(size * room / tag.offsetWidth * 10) / 10;
        tag.style.fontSize = size + 'cqw';
      }
    }
  }

  function setLight(card, x, y, on) {
    // x, y: 0..1 über die Karte
    var s = card.style;
    s.setProperty('--px', (x * 100).toFixed(1) + '%');
    s.setProperty('--py', (y * 100).toFixed(1) + '%');
    s.setProperty('--mx', ((x - .5) * 2).toFixed(3));
    s.setProperty('--my', ((y - .5) * 2).toFixed(3));
    s.setProperty('--rx', ((.5 - y) * 2 * MAX_TILT).toFixed(2) + 'deg');
    s.setProperty('--ry', ((x - .5) * 2 * MAX_TILT).toFixed(2) + 'deg');
    s.setProperty('--on', on);
  }

  function rest(card) {
    card.classList.remove('is-tilting');
    setLight(card, .5, .3, 0);
    card.style.setProperty('--rx', '0deg');
    card.style.setProperty('--ry', '0deg');
  }

  function setPhoto(card, url, focus) {
    var view = card.querySelector('.wc-view');
    if (!view) return;
    var img = view.querySelector('.wc-photo');
    card.classList.toggle('has-photo', !!url);
    if (focus) card.style.setProperty('--photo-pos', focus); else card.style.removeProperty('--photo-pos');
    if (!url) { if (img) img.remove(); return; }
    if (!img) {
      img = el('img', 'wc-photo');
      img.alt = '';
      view.insertBefore(img, view.querySelector('.wc-grade'));
    }
    img.src = url;
  }

  function enableTilt(card, opts) {
    card.setAttribute('data-tilt', opts && opts.scroll ? 'scroll' : 'on');
    var frame = 0, last = null;
    function apply() {
      frame = 0;
      if (!last) return;
      var r = card.getBoundingClientRect();
      var x = Math.min(1, Math.max(0, (last.clientX - r.left) / r.width));
      var y = Math.min(1, Math.max(0, (last.clientY - r.top) / r.height));
      setLight(card, x, y, 1);
    }
    card.addEventListener('pointermove', function (e) {
      if (e.pointerType === 'touch' && !card.classList.contains('is-tilting')) return;
      last = e;
      card.classList.add('is-tilting');
      if (!frame) frame = requestAnimationFrame(apply);
    });
    card.addEventListener('pointerdown', function (e) {
      last = e;
      card.classList.add('is-tilting');
      if (card.setPointerCapture) { try { card.setPointerCapture(e.pointerId); } catch (err) {} }
      if (!frame) frame = requestAnimationFrame(apply);
    });
    ['pointerleave', 'pointerup', 'pointercancel'].forEach(function (type) {
      card.addEventListener(type, function (e) {
        if (type === 'pointerleave' && e.pointerType === 'touch') return;
        last = null;
        rest(card);
      });
    });
    return card;
  }

  /* Einmal Licht über die Karte ziehen, z. B. wenn sie ins Bild kommt. */
  function wobble(card) {
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var start = null, dur = 1500;
    function step(t) {
      if (start === null) start = t;
      var p = (t - start) / dur;
      if (p >= 1 || card.classList.contains('is-tilting')) { if (p >= 1) rest(card); return; }
      var a = p * Math.PI * 2;
      setLight(card, .5 + Math.sin(a) * .42, .42 - Math.cos(a) * .3, Math.sin(p * Math.PI));
      requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  /* Lagesensor: iOS verlangt eine Freigabe nach einem Tipp. Gibt ein Promise<boolean> zurück. */
  function enableGyro() {
    var DOE = window.DeviceOrientationEvent;
    if (!DOE) return Promise.resolve(false);
    var ask = typeof DOE.requestPermission === 'function' ? DOE.requestPermission() : Promise.resolve('granted');
    return ask.then(function (state) {
      if (state !== 'granted') return false;
      var zero = null;
      window.addEventListener('deviceorientation', function (e) {
        if (e.beta == null || e.gamma == null) return;
        if (!zero) zero = { b: e.beta, g: e.gamma };
        var x = .5 + Math.max(-1, Math.min(1, (e.gamma - zero.g) / 25)) / 2;
        var y = .5 + Math.max(-1, Math.min(1, (e.beta - zero.b) / 25)) / 2;
        var cards = document.querySelectorAll('.wc-card[data-tilt]:not(.is-tilting)');
        for (var i = 0; i < cards.length; i++) setLight(cards[i], x, y, 1);
      });
      return true;
    }).catch(function () { return false; });
  }

  window.WorldCards = { render: render, fitTag: fitTag, setPhoto: setPhoto, enableTilt: enableTilt, enableGyro: enableGyro, wobble: wobble, rest: rest, setLight: setLight, RARITY: RARITY };
})();
