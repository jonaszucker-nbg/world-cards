/* World Cards – eigene Fotos.
   Fotos werden vom Gerät gewählt, per Dateiname einer Karte zugeordnet und nur in diesem
   Browser gespeichert (IndexedDB). Nichts wird hochgeladen.

   WorldCardsPhotos.match(dateiname, karten)   -> { card } | { ambiguous: [karten] } | null
   WorldCardsPhotos.importFiles(dateien, karten) -> Promise<{ matched, unmatched, ambiguous, failed }>
   WorldCardsPhotos.all()                      -> Promise<[{ id, blob, name }]>
   WorldCardsPhotos.clear()                    -> Promise */
(function () {
  'use strict';

  var DB_NAME = 'world-cards', STORE = 'fotos', MAX_SIDE = 1200;

  /* ── Speicher ── */
  function open() {
    return new Promise(function (resolve, reject) {
      var req;
      try { req = indexedDB.open(DB_NAME, 1); } catch (err) { reject(err); return; }
      req.onupgradeneeded = function () { req.result.createObjectStore(STORE); };
      req.onsuccess = function () { resolve(req.result); };
      req.onerror = function () { reject(req.error); };
    });
  }
  function run(mode, work) {
    return open().then(function (db) {
      return new Promise(function (resolve, reject) {
        var tx = db.transaction(STORE, mode), out;
        tx.oncomplete = function () { db.close(); resolve(out); };
        tx.onerror = tx.onabort = function () { db.close(); reject(tx.error); };
        out = work(tx.objectStore(STORE));
      });
    });
  }
  function all() {
    var rows = [];
    return run('readonly', function (store) {
      store.openCursor().onsuccess = function (e) {
        var cur = e.target.result;
        if (!cur) return;
        rows.push({ id: cur.key, blob: cur.value.blob, name: cur.value.name });
        cur.continue();
      };
    }).then(function () { return rows; });
  }
  function save(records) {
    return run('readwrite', function (store) {
      records.forEach(function (r) { store.put({ blob: r.blob, name: r.name, saved: Date.now() }, r.id); });
    });
  }
  function clear() { return run('readwrite', function (store) { store.clear(); }); }

  /* ── Dateiname → Karte ── */
  function norm(s) {
    return String(s).toLowerCase()
      .replace(/ø/g, 'o').replace(/æ/g, 'ae').replace(/ß/g, 'ss')
      .normalize('NFD').replace(/[̀-ͯ]/g, '');
  }
  function tokens(s) { return norm(s).split(/[^a-z0-9]+/).filter(Boolean); }

  // Wo steht `part` als zusammenhängende Folge in `whole`? 0 = ganz, 1 = am Ende, 2 = am Anfang, 3 = mittendrin, 99 = gar nicht
  function rank(whole, part) {
    if (!part.length || part.length > whole.length) return 99;
    var best = 99;
    for (var i = 0; i + part.length <= whole.length; i++) {
      var hit = true;
      for (var j = 0; j < part.length; j++) if (whole[i + j] !== part[j]) { hit = false; break; }
      if (!hit) continue;
      var r = part.length === whole.length ? 0 : i + part.length === whole.length ? 1 : i === 0 ? 2 : 3;
      if (r < best) best = r;
    }
    return best;
  }

  function match(fileName, cards) {
    var base = String(fileName).replace(/^.*[\\/]/, '').replace(/\.[^.]+$/, '');
    var t = tokens(base);
    if (!t.length) return null;
    var i, c;
    // Karten-ID (z. B. eu-007) gewinnt immer
    for (i = 0; i < cards.length; i++) {
      c = cards[i];
      if (rank(t, tokens(c.id)) < 99 || t.join('') === tokens(c.id).join('')) return { card: c };
    }
    var best = [], bestRank = 99;
    for (i = 0; i < cards.length; i++) {
      c = cards[i];
      var r = rank(t, tokens(c.gamertag));
      if (r < bestRank) { best = [c]; bestRank = r; }
      else if (r === bestRank && r < 99) best.push(c);
    }
    if (!best.length) return null;
    if (best.length === 1) return { card: best[0] };
    // Gleichstand (z. B. Atomic und AtomiK): die genaue Schreibweise entscheidet
    var exact = best.filter(function (k) { return base.indexOf(k.gamertag.replace(/\.$/, '')) !== -1; });
    if (exact.length === 1) return { card: exact[0] };
    return { ambiguous: best };
  }

  /* ── Bild verkleinern, damit auch viele Fotos in den Speicher passen ── */
  function shrink(file) {
    if (!window.createImageBitmap) return Promise.resolve(file);
    return createImageBitmap(file, { imageOrientation: 'from-image' })
      .catch(function () { return createImageBitmap(file); })
      .then(function (bmp) {
        var scale = Math.min(1, MAX_SIDE / Math.max(bmp.width, bmp.height));
        if (scale === 1 && file.size < 700 * 1024) { if (bmp.close) bmp.close(); return file; }
        var canvas = document.createElement('canvas');
        canvas.width = Math.round(bmp.width * scale);
        canvas.height = Math.round(bmp.height * scale);
        canvas.getContext('2d').drawImage(bmp, 0, 0, canvas.width, canvas.height);
        if (bmp.close) bmp.close();
        // Freisteller (PNG, WebP) behalten ihre Transparenz
        var type = /png|webp/.test(file.type) ? 'image/webp' : 'image/jpeg';
        return new Promise(function (resolve) {
          canvas.toBlob(function (blob) { resolve(blob || file); }, type, .88);
        });
      });
  }

  function isImage(file) {
    return /^image\//.test(file.type) || /\.(jpe?g|png|webp|gif|avif|bmp)$/i.test(file.name);
  }

  function importFiles(fileList, cards) {
    var files = Array.prototype.slice.call(fileList).filter(isImage);
    var result = { matched: [], unmatched: [], ambiguous: [], failed: [] };
    var jobs = [];
    files.forEach(function (file) {
      var m = match(file.name, cards);
      if (!m) { result.unmatched.push(file.name); return; }
      if (m.ambiguous) { result.ambiguous.push({ name: file.name, cards: m.ambiguous }); return; }
      jobs.push(shrink(file).then(function (blob) {
        result.matched.push({ id: m.card.id, gamertag: m.card.gamertag, name: file.name, blob: blob });
      }, function () { result.failed.push(file.name); }));
    });
    return Promise.all(jobs).then(function () {
      if (!result.matched.length) return result;
      return save(result.matched).then(function () {
        if (navigator.storage && navigator.storage.persist) { try { navigator.storage.persist().catch(function () {}); } catch (err) {} }
        return result;
      });
    });
  }

  window.WorldCardsPhotos = { match: match, importFiles: importFiles, all: all, clear: clear };
})();
