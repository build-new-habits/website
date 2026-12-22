# buildnewhabits.co.uk

22 Dec 2026 v3

v3: Alongside: Home is hidden until its own launch (see "Hiding and showing Home").

v2: the policies (privacy, terms, keeping you safe, complaints) for both
apps, each as a page and a branded PDF.

The Alongside family website, served by GitHub Pages from `main` at
buildnewhabits.co.uk (CNAME). **Anything merged to `main` goes live.**

| Where | What | How it is made |
|---|---|---|
| `/` | The Alongside family front page | `tools/build-pages.py` |
| `/home/…` | Alongside: Home: overview, How it works (six situations), Free and Hearth | `tools/build-pages.py` |
| `/about/`, `/accessibility/` | The family's About and accessibility statement | `tools/build-pages.py` |
| `/move/`, `/move/how-it-works/` | Alongside: Move's pages | Hand-written, `css/main.css`, `js/site.js` |
| `/policies/`, `/privacy/`, `/terms/`, `/safeguarding/`, `/home/privacy/`, `/home/terms/`, `/complaints/` | Every policy for Move and Home, each with a PDF in `assets/policies/` | Words in BNH-Files; `tools/policies/sync.py`, then `tools/build-policies.py`, then `tools/build-pages.py` |
| `/edit-plan/` | Move's physio link page (not in the menu) | Hand-written |
| Retired pages (`/how-it-works/`, `/who-its-for/`, …) | Send old links on | Hand-written |

**Design:** the Build New Habits brand guide and the website concept, in
BNH-Files (`Business/Brand/`). `css/alongside.css` and `js/alongside.js`
carry the family design and the Display settings (text size, theme,
contrast, font, movement), which every family page has.

**Logos:** `assets/brand/`. The wordmark is Figtree SemiBold outlines (OFL)
with the teal dot as its own circle; the BNH mark is traced from the
original artwork. The `-ink`, `-white`, `-teal` and `-light` files are fixed
colours for documents; the plain files take `currentColor`.

**Fonts:** `assets/fonts/` (Inter, Newsreader, Atkinson Hyperlegible; all
OFL), served from this site, never a third party.

**Screens:** `assets/screens/`: real app screens with example data (Home:
guest mode with a made-up household; Move: its recorded screens).

## Changing a family page

Edit the words in `tools/build-pages.py`, run `python3 tools/build-pages.py`,
and commit the pages it writes. Never edit the written pages by hand.

## Hiding and showing Home

Graeme, 22 Dec 2026: Alongside: Home is hidden for now, pencilled to return
about September or October 2027. `SHOW_HOME = False` in `tools/build-pages.py`
takes it out of the front page, menu, About, Accessibility and Policies.
Home's own pages, policies and PDFs stay at their addresses, unlisted
(`noindex`, not in `sitemap.xml`), because the Home app opens
`/home/help/...` and `/home/free-and-hearth/`.

To bring it back: set `SHOW_HOME = True`, run `python3 tools/build-pages.py`,
put the `/home/` addresses back in `sitemap.xml` (see v11 in git), publish a
complaints page that names Home again, and change test 12 in
`alongside-app`'s `tools/verify-website.mjs`.

## Changing a policy

The words are written in BNH-Files (`Compliance (our own route)/2 Public
documents/` for each app); `tools/policies/sources.json` says which file is
which. To publish a new version: point `sources.json` at it, then run

```
python3 tools/policies/sync.py /path/to/BNH-Files   # copies, without the draft box
pip install markdown weasyprint                      # once
python3 tools/build-policies.py                      # page bodies and PDFs
python3 tools/build-pages.py                         # the pages
```

The PDFs are tagged (PDF/UA-1) and not password-locked: locking can stop
screen readers reading them.

## Checks

- Move's claims and pages: `tools/verify-website.mjs` in `alongside-app`
  (clone this repo beside it, or set `WEBSITE`).
- Home's claims against the app: to come, as a gate in Home-OS.
