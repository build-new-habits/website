# buildnewhabits.co.uk

29 Nov 2026 v1

The Alongside family website, served by GitHub Pages from `main` at
buildnewhabits.co.uk (CNAME). **Anything merged to `main` goes live.**

| Where | What | How it is made |
|---|---|---|
| `/` | The Alongside family front page | `tools/build-pages.py` |
| `/home/…` | Alongside: Home: overview, How it works (six situations), Free and Hearth | `tools/build-pages.py` |
| `/about/`, `/accessibility/` | The family's About and accessibility statement | `tools/build-pages.py` |
| `/move/`, `/move/how-it-works/` | Alongside: Move's pages | Hand-written, `css/main.css`, `js/site.js` |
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

## Checks

- Move's claims and pages: `tools/verify-website.mjs` in `alongside-app`
  (clone this repo beside it, or set `WEBSITE`).
- Home's claims against the app: to come, as a gate in Home-OS.
