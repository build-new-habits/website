/* site.js
 * 07 Dec 2026 v17
 *
 * v17 - The footer links to Policies (privacy, terms, keeping you safe,
 *   complaints, for both apps), as on the family pages.
 *
 * 04 Dec 2026 v16
 *
 * v16 - Comment only: the physio link's page is named in words, so a search
 *   of this file for its address finds only a link (there is none).
 *
 * v15 - The Layout button (phone or laptop) beside Display, as on the
 *   family pages; js/alongside.js makes it work.
 *
 * v14 - Move's pages wear the family look (Graeme, 2 Dec 2026): the header
 *   is the family header (the Alongside: Move lockup, the same menu as
 *   before, and the Display button that js/alongside.js opens), and the
 *   footer is the family footer, with About beside Accessibility. Load this
 *   before js/alongside.js, so the Display button is there to be found.
 *   A page still on css/main.css (the physio link's page) has no data-brand on its body
 *   and keeps the old header and footer.
 *
 * v13 - The front page is now the Alongside family page; Move's pages moved
 *   to /move/ (Graeme, 28-29 Nov 2026). Move's header: the name links to
 *   Move's own home (/move/), and the menu is Alongside (the family front
 *   page), How it works and About. The family pages have their own header,
 *   written by tools/build-pages.py.
 *
 * v12 — 18 Nov 2026: the product is named Alongside: Move in full (Graeme,
 *   18 Nov: "that's what it is"), so a family home page can come later
 *   without rewording the Move pages.
 *
 * v11 — WEB-TRIM (master schedule row 9b; Graeme, 07 Nov: "far far far too
 *   many words … too busy"). Three pages: Home, How it works, About, shown
 *   as plain links (no Menu button needed for three). The layout toggle is
 *   gone. The footer keeps Accessibility and the email address, written
 *   out (an email link does nothing for many people); Privacy and Terms
 *   return when their pages exist, never as "coming soon" links.
 *   Giving back is held until Graeme has something to say (07 Nov).
 *
 * v10 — A-10: Accessibility added to the footer.
 * v9 — Domain-migration prep: every link built from BASE_PATH.
 * Earlier history: see the archive in BNH-Files
 *   (Archive/website_web-trim_07nov2026/live-before-48cf877/js/site.js).
 */

(function () {
  "use strict";

  // On *.github.io this repo is served under /website/; on the custom
  // domain at the root. Build every path as BASE_PATH + "/page/".
  var BASE_PATH = /(^|\.)github\.io$/.test(window.location.hostname)
    ? "/website"
    : "";

  var NAV_LINKS = [
    { label: "Alongside", href: BASE_PATH + "/" },
    { label: "How it works", href: BASE_PATH + "/move/how-it-works/" },
    { label: "About", href: BASE_PATH + "/about/" }
  ];

  var FOOTER_LINKS = [
    { label: "About", href: BASE_PATH + "/about/" },
    { label: "Accessibility", href: BASE_PATH + "/accessibility/" },
    { label: "Policies", href: BASE_PATH + "/policies/" }
  ];

  function norm(p) { return p.endsWith("/") ? p : p + "/"; }
  function isCurrent(href) { return norm(window.location.pathname) === norm(href); }

  // Pages on the family stylesheet say which layer they are (body data-brand).
  var FAMILY = !!document.body.getAttribute("data-brand");

  function renderOldNav(mount) {
    var links = NAV_LINKS.map(function (l) {
      return '<li><a href="' + l.href + '"' + (isCurrent(l.href) ? ' aria-current="page"' : "") + ">" + l.label + "</a></li>";
    }).join("");
    mount.innerHTML =
      '<header class="site-header"><div class="wrap">' +
        '<a class="brand" href="' + BASE_PATH + '/move/"><img src="' + BASE_PATH + '/assets/logo.png" alt="" width="32" height="32">Alongside: Move</a>' +
        '<nav aria-label="Main"><ul class="nav-links">' + links + "</ul></nav>" +
      "</div></header>";
  }

  function renderOldFooter(mount) {
    mount.innerHTML =
      '<footer class="site-footer"><div class="wrap"><a href="' + BASE_PATH + '/accessibility/">Accessibility</a>' +
        '<span class="email">hello@buildnewhabits.co.uk</span>' +
        "<span>&copy; " + new Date().getFullYear() + " Build New Habits</span>" +
      "</div></footer>";
  }

  var DISPLAY_ICON = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/></svg>';

  function renderNav() {
    var mount = document.getElementById("site-nav");
    if (!mount) return;
    if (!FAMILY) return renderOldNav(mount);
    var links = NAV_LINKS.map(function (l) {
      return '<a href="' + l.href + '"' + (isCurrent(l.href) ? ' aria-current="page"' : "") + ">" + l.label + "</a>";
    }).join("");
    mount.outerHTML =
      '<header class="site"><div class="wrap bar">' +
        '<a class="brand mlock" href="' + BASE_PATH + '/move/"' + (isCurrent(BASE_PATH + "/move/") ? ' aria-current="page"' : "") + '><span>Alongside: <b>Move</b></span></a>' +
        '<nav class="main" aria-label="Main">' + links + "</nav>" +
        '<button class="lbtn" type="button" data-layout-toggle hidden><span data-show="wide"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="5" width="16" height="11" rx="1.5"/><path d="M2 19h20"/></svg><span class="t">Laptop</span></span><span data-show="narrow"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="7" y="3" width="10" height="18" rx="2"/><path d="M11 18h2"/></svg><span class="t">Phone</span></span></button>' +
        '<button class="dbtn" type="button" data-open-display hidden>' + DISPLAY_ICON + "Display</button>" +
      "</div></header>";
  }

  function renderFooter() {
    var mount = document.getElementById("site-footer");
    if (!mount) return;
    if (!FAMILY) return renderOldFooter(mount);
    var links = FOOTER_LINKS.map(function (l) {
      return '<a href="' + l.href + '">' + l.label + "</a>";
    }).join("");
    mount.outerHTML =
      '<footer class="site"><div class="wrap">' +
        '<span class="c"><span class="bnh" aria-hidden="true"></span>&copy; Build New Habits</span>' + links +
        '<span class="small email">hello@buildnewhabits.co.uk</span>' +
      "</div></footer>";
  }

  renderNav();
  renderFooter();
})();
