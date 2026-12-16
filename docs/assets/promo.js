// Баннеры в слотах .promo-slot. Что показывать — в banners.json рядом с этим файлом.
// Формат banners.json:
// {"geo_endpoint": "https://ipapi.co/json/",            // необязательно; без него страны не проверяются
//  "banners": [{"slot": "in-article", "img": "promo/coinplay-1.webp", "href": "https://...",
//               "alt": "...", "w": 1200, "h": 400, "countries": ["CA", "MX"], "exclude_regions": ["ON", "AB"]}]}
// "lang": "en" | "es" | "pt" — баннер для страниц на этом языке (по <html lang>). Если для языка страницы баннеров нет, берутся баннеры без lang, а если нет и их — любые.
// Пустой список — слоты ничего не показывают.
(function () {
  var slots = document.querySelectorAll('.promo-slot');
  if (!slots.length) return;
  var base = document.currentScript ? document.currentScript.src.replace(/promo\.js.*$/, '') : '';
  fetch(base + 'banners.json', {cache: 'no-cache'}).then(function (r) { return r.json(); }).then(function (cfg) {
    var list = (cfg && cfg.banners) || [];
    if (!list.length) return;
    var geo = cfg.geo_endpoint ? fetch(cfg.geo_endpoint).then(function (r) { return r.json(); }).catch(function () { return null; }) : Promise.resolve(null);
    geo.then(function (g) {
      var cc = g && (g.country_code || g.country), rc = g && (g.region_code || '');
      var pl = (document.documentElement.lang || 'en').slice(0, 2).toLowerCase();
      var notes = {en: '18+ · Gambling involves risk. Play responsibly.', es: '18+ · El juego implica riesgos. Juega con responsabilidad.', pt: '18+ · Jogos envolvem risco. Jogue com responsabilidade.'};
      var used = {};
      slots.forEach(function (slot) {
        var b = list.filter(function (x) {
          if (x.slot !== slot.getAttribute('data-slot')) return false;
          if (x.countries && x.countries.length) {
            if (!cc || x.countries.indexOf(cc) < 0) return false;
            if (x.exclude_regions && x.exclude_regions.indexOf(rc) >= 0) return false;
          }
          return true;
        });
        var byLang = b.filter(function (x) { return x.lang === pl; });
        var noLang = b.filter(function (x) { return !x.lang; });
        b = byLang.length ? byLang : (noLang.length ? noLang : b);
        if (!b.length) return;
        var fresh = b.filter(function (x) { return !used[x.img]; });
        if (fresh.length) b = fresh;
        b = b[Math.floor(Math.random() * b.length)];
        used[b.img] = 1;
        var a = document.createElement('a');
        a.href = b.href; a.rel = 'sponsored noopener'; a.className = 'promo';
        var img = document.createElement('img');
        img.src = base + b.img; img.alt = b.alt || ''; img.loading = 'lazy';
        if (b.w) img.width = b.w; if (b.h) img.height = b.h;
        a.appendChild(img);
        var note = document.createElement('small');
        note.textContent = notes[pl] || notes.en;
        slot.appendChild(a); slot.appendChild(note);
      });
    });
  }).catch(function () {});
})();
