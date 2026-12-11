/* World Cards – eigene Fotos.
   Ein Foto wird an der Karte gewählt, verkleinert und nur in diesem Browser gespeichert (IndexedDB).
   Nichts wird hochgeladen.

   WorldCardsPhotos.set(kartenId, datei) -> Promise<{ blob, stored }>  stored = false: nur für diesen Besuch
   WorldCardsPhotos.remove(kartenId)     -> Promise
   WorldCardsPhotos.all()                -> Promise<[{ id, blob, saved }]>
   WorldCardsPhotos.clear()              -> Promise */
(function () {
  'use strict';

  var DB_NAME = 'world-cards', STORE = 'fotos', MAX_SIDE = 1200;

  /* ── Speicher: Schlüssel ist die Karten-ID ── */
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
        rows.push({ id: cur.key, blob: cur.value.blob, saved: cur.value.saved || 0 });
        cur.continue();
      };
    }).then(function () { return rows; });
  }
  function remove(id) { return run('readwrite', function (store) { store.delete(id); }); }
  function clear() { return run('readwrite', function (store) { store.clear(); }); }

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

  /* Lehnt ab, wenn die Datei kein lesbares Bild ist. Kann nur nicht gespeichert werden, kommt stored: false zurück. */
  function set(id, file) {
    return shrink(file).then(function (blob) {
      return run('readwrite', function (store) {
        store.put({ blob: blob, name: file.name || '', saved: Date.now() }, id);
      }).then(function () {
        if (navigator.storage && navigator.storage.persist) { try { navigator.storage.persist().catch(function () {}); } catch (err) {} }
        return { blob: blob, stored: true };
      }, function () { return { blob: blob, stored: false }; });
    });
  }

  window.WorldCardsPhotos = { set: set, remove: remove, all: all, clear: clear };
})();
