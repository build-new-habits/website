/* js/alongside.js
 * 3 Dec 2026 v3
 *
 * v3 - Phone or laptop layout (Graeme, 3 Dec 2026). Display has a Layout
 *   group (Match my device, Phone, Laptop), and the header's Layout button
 *   swaps between phone and laptop in one click. Both are kept with the
 *   other Display choices; the head script's alongsideLayout() applies them.
 *
 * v2 - The switch pauses the video it hides (Home's videos).
 * v1 - The Alongside family site. Three jobs, nothing else:
 *   1. Display: the apps' settings (text size, theme, contrast, font,
 *      movement) in a panel behind the header's Display button. Kept in this
 *      browser only (localStorage), never sent anywhere. The <head> of every
 *      page applies the saved choices before it draws, so nothing flashes.
 *      Without JavaScript there is no button, and the page follows the
 *      device's own settings.
 *   2. The Free / Hearth switches: they show one tier's screen, caption and
 *      steps. Both tiers' steps are in the HTML, so the page reads without
 *      JavaScript too.
 *   3. Bands rise into place as they arrive, unless movement is reduced.
 */
(function () {
  'use strict';
  var root = document.documentElement;
  var KEY = 'alongside-display';
  function read() { try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; } }
  function save(p) { try { localStorage.setItem(KEY, JSON.stringify(p)); } catch (e) { /* kept for this visit only */ } }

  /* ---- 1. Display ---- */
  var GROUPS = [
    { key: 'text', legend: 'Text size', options: [['standard', 'Standard'], ['large', 'Large'], ['largest', 'Largest']] },
    { key: 'look', legend: 'Theme', options: [['device', 'Match my device'], ['light', 'Light'], ['dark', 'Dark']] },
    { key: 'contrast', legend: 'Contrast', options: [['standard', 'Standard'], ['high', 'High']] },
    { key: 'font', legend: 'Font', options: [['standard', 'Standard'], ['easy', 'Easier to read']] },
    { key: 'motion', legend: 'Movement', options: [['device', 'Match my device'], ['reduce', 'Reduce']] },
    { key: 'view', legend: 'Layout', options: [['device', 'Match my device'], ['phone', 'Phone'], ['laptop', 'Laptop']] }
  ];
  var dlg = document.createElement('dialog');
  dlg.className = 'dp';
  dlg.setAttribute('aria-labelledby', 'dp-h');
  dlg.innerHTML =
    '<div class="top"><h2 id="dp-h" class="h">Display</h2>' +
    '<button class="x" type="button" data-close aria-label="Close Display"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>' +
    '<div class="inner">' + GROUPS.map(function (g) {
      return '<fieldset><legend>' + g.legend + '</legend><div class="seg">' + g.options.map(function (o) {
        return '<label><input type="radio" name="dp-' + g.key + '" value="' + o[0] + '"><span>' + o[1] + '</span></label>';
      }).join('') + '</div></fieldset>';
    }).join('') +
    '<p class="note">Changes show straight away. They are kept on this device only, and match the settings in the apps.</p></div>';
  document.body.appendChild(dlg);

  var opener = null;
  function sync() {
    GROUPS.forEach(function (g) {
      var r = dlg.querySelector('input[name="dp-' + g.key + '"][value="' + root.dataset[g.key] + '"]');
      if (r) r.checked = true;
    });
  }
  function open(e) {
    opener = e.currentTarget; sync();
    if (typeof dlg.showModal === 'function') dlg.showModal(); else dlg.setAttribute('open', '');
  }
  document.querySelectorAll('[data-open-display]').forEach(function (b) { b.hidden = false; b.addEventListener('click', open); });
  dlg.querySelector('[data-close]').addEventListener('click', function () { dlg.close(); });
  dlg.addEventListener('close', function () { if (opener) opener.focus(); });
  dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
  dlg.addEventListener('change', function (e) {
    var t = e.target; if (!t.name) return;
    var key = t.name.replace('dp-', '');
    root.dataset[key] = t.value;
    var p = read(); p[key] = t.value; save(p);
    if (key === 'motion') setAnim();
    if (key === 'view') applyLayout();
  });

  /* ---- 1b. Layout: phone or laptop ---- */
  var lbtns = document.querySelectorAll('[data-layout-toggle]');
  function applyLayout() {
    if (window.alongsideLayout) window.alongsideLayout();
    var wide = root.dataset.layout === 'wide';
    lbtns.forEach(function (b) {
      b.setAttribute('aria-label', wide ? 'Laptop layout. Switch to phone layout' : 'Phone layout. Switch to laptop layout');
    });
  }
  lbtns.forEach(function (b) {
    b.hidden = false;
    b.addEventListener('click', function () {
      var view = root.dataset.layout === 'wide' ? 'phone' : 'laptop';
      root.dataset.view = view;
      var p = read(); p.view = view; save(p);
      applyLayout();
    });
  });
  window.addEventListener('resize', applyLayout);
  applyLayout();

  /* ---- 2. Free / Hearth switches ---- */
  document.querySelectorAll('[data-tier-scope]').forEach(function (scope) {
    var buttons = scope.querySelectorAll('[data-tier]');
    buttons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var tier = btn.dataset.tier;
        buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b === btn)); });
        scope.querySelector('[data-tier-note]').textContent = 'Showing the app on ' + btn.textContent + '.';
        scope.querySelectorAll('[data-for]').forEach(function (el) {
          el.hidden = el.dataset.for !== tier;
          if (el.hidden) el.querySelectorAll('video').forEach(function (v) { v.pause(); });
        });
      });
    });
    scope.querySelectorAll('[data-for="hearth"]').forEach(function (el) { el.hidden = true; });
  });

  /* ---- 3. Bands rise into place ---- */
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } });
  }, { rootMargin: '0px 0px -8% 0px' }) : null;
  function reduced() {
    return root.dataset.motion === 'reduce' || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  }
  function setAnim() {
    var all = document.querySelectorAll('.rise');
    if (reduced() || !io) { root.classList.remove('anim'); all.forEach(function (el) { el.classList.add('in'); }); return; }
    root.classList.add('anim');
    all.forEach(function (el) { if (!el.classList.contains('in')) io.observe(el); });
  }
  setAnim();
})();
