# UmbraEdit Documentation Overhaul — Plan

**Status:** PROPOSED — awaiting decisions on §2 (architecture) and §7 (open questions)
**Scope target:** Match the layout/UX of `https://novelwriter.io/docs/index.html`, translated into 10 languages, with annotated feature screenshots and an automated build→commit→publish pipeline.

---

## 1. Current State (what exists today)

| Area | State | Gap |
|------|-------|-----|
| Docs engine | Sphinx 9 + `sphinx_book_theme` (PyData) — **same theme as novelwriter.io** | None; the layout skeleton already exists |
| Publishing | `utils/wp_deploy_docs.py` extracts page content into WordPress pages | **Strips the Sphinx layout** (nav, breadcrumbs, language switcher) — the core conflict |
| Translations | Only `fr` exists (`docs/source/locales/`) | Need DE, EN, ES, FR, IT, JA, KO, PT, RU, ZH (10) |
| Version display | `conf.py` bug: `release = "20" + version` → renders `202026.12.002` | Must show `2026.12.002` + Release/Docs dates |
| Useful Links | Hard-coded in `index.rst` (old CrowdIn/PyPi/Fosstodon set) | Replace with the new link set |
| Images | `docs/source/images/` has 2 files; richer set in `/Images` | Consolidate on `/Images` |
| Screenshots | `umbra-shot` directive exists (`_static/shots/{name}-{light,dark}.png`) | No capture/annotation workflow |
| novelWriter refs | 4 `.rst` files mention it | Reframe as "basis/origin", not "UmbraEdit docs" |
| PDF | `docs-pdf` builds `manual.pdf` + `manual_{lang}.pdf` | No "choose a language PDF" landing page |

---

## 2. ⚠️ Critical Architecture Decision (must be made first)

The requested layout (left nav column, right content, breadcrumb trail, language dropdown, PDF links) is a **static Sphinx site** layout — exactly what `novelwriter.io/docs` is. The current WordPress pipeline **extracts only article text and discards the theme chrome**, so it can never produce that layout on its own.

There are two viable paths:

### Option A — Host the static Sphinx site (RECOMMENDED)
Build the Sphinx docs as a complete static site and serve it at the docs URL. All requested features (sidebar nav, breadcrumbs, i18n language switcher, PDF downloads) come "for free" from the theme + a small amount of template work.

- **Pros:** Exact target layout; i18n/PDF/nav are native; far less custom code; matches the reference site precisely.
- **Cons:** Requires a place to serve static files. Under a WordPress `/edit/` install this needs the server to serve static files at `/edit/docs/` (or a subdomain like `docs.umbratools.com`, or a separate path). The WordPress "Docs" page becomes a link/redirect or a thin wrapper.
- **Publish target options:**
  1. Subdomain: `docs.umbratools.com` (cleanest; GitHub Pages/Cloudflare/S3)
  2. Subpath: `umbratools.com/edit/docs/` served as static (needs server rule to bypass WordPress)
  3. Keep WordPress `/edit/docs` as a landing page that links to the static docs

### Option B — Replicate the layout inside WordPress
Keep extracting content to WordPress, but rebuild left-nav, breadcrumbs, language dropdown, and PDF links as WordPress pages/menus/custom templates.

- **Pros:** Stays entirely within the existing WordPress stack.
- **Cons:** Significant custom theme/template work; fragile; will never match the Sphinx layout exactly; i18n and PDF selection must be hand-built; high maintenance.

> **Recommendation: Option A.** The requirements are a near-exact match for a static Sphinx site, and Option B would mean re-implementing in WordPress what Sphinx already provides. **Decision needed from you** (see §7). Everything downstream assumes Option A unless you choose B.

---

## 3. Phase 1 — Foundation Fixes (small, unblock everything else)

- [ ] **Fix the version bug** in `docs/source/conf.py`: remove the `"20" +` prefix so `2026.12.002` renders correctly.
- [ ] **Add release metadata block** to the docs index (mirroring novelwriter.io):
  - `Release Version: 2026.12.002`
  - `Release Date: <date>` (from the release/tag)
  - `Docs Updated: <build date>`
  - Drive these from build-time values (tag date + build date) so they stay current.
- [ ] **Replace Useful Links** in `index.rst` with the new set (see §4 for the exact list).
- [ ] **Consolidate images**: make `/Volumes/1TB_APL_Storage/UmbraEdit/Images` the source of truth; copy/sync referenced images into `docs/source/images/` (or `_static/`) at build time so the repo stays self-contained.
- [ ] Verify a clean local build: `uv run pkgutils.py docs-html en`.

## 4. Phase 2 — Layout, Navigation & Header Features

Target: novelwriter.io/docs structure.

- [ ] **Left column navigation** — already provided by `sbt-sidebar-nav`; confirm all sections render (Getting Started, User Interface, Other Features, In-Depth, Technical, Extended Manual).
- [ ] **Breadcrumb trail** at top: `Home → Documentation` (and deeper `… → <section> → <page>`). Implement via Sphinx `pydata-sphinx-theme` breadcrumbs or a small custom template partial.
- [ ] **Language dropdown (far right)** in the header:
  - One entry per target language (DE, EN, ES, FR, IT, JA, KO, PT, RU, ZH).
  - Each entry links to that language's docs page: `Home → Documentation → {lang}` (e.g. `/edit/docs/it/`).
  - Implement as a theme header item or a custom HTML partial in `_templates/`.
- [ ] **PDF link at top** of each page → a **PDF selection page** listing the latest PDF per language (DE…ZH). Create `docs/source/pdf-versions.rst` (or reuse a `more/` page) and link to it; each entry points to the built `manual_{lang}.pdf`.
- [ ] **Top nav links** (Home, Documentation, Downloads, etc.) consistent with the reference site, pointing at UmbraEdit URLs.

### Useful Links (exact new set to use)
```
Website:            https://umbratools.com/edit
Documentation:      https://umbratools.com/edit/docs
Public Releases:    https://github.com/bdmurphy73/UmbraEdit
Source Code:        https://github.com/bdmurphy73/UmbraEdit
Source Releases:    https://github.com/bdmurphy73/UmbraEdit/Releases
Issue Tracker:      https://github.com/bdmurphy73/UmbraEdit#issues
Feature Discussions:https://github.com/bdmurphy73/UmbraEdit#discussions
Internationalization: Through Umbra Audio
```
> Note: the last item ("Through Umbra Audio") is unusual for an i18n link — confirm intended target (see §7).

## 5. Phase 3 — Internationalization (10 languages)

Target languages: **DE, EN, ES, FR, IT, JA, KO, PT, RU, ZH**.

- [ ] Add all 10 languages to `docs/source/locales/config.toml` (currently only `fr`).
- [ ] Generate `.po` scaffolding: `pkgutils.py docs-lupdate <langs>` (sphinx-intl).
- [ ] **Monthly translation gate:** translations are only processed when the **month** component of `2026.MM.XXX` changes.
  - Build/CI detects `MM` change → triggers translation refresh for all languages.
  - Within a month, only English (source) is rebuilt; other languages reuse the last month's translation unless re-triggered.
- [ ] Translation source: confirm whether strings are translated by humans, by AI via the **Umbra Audio** pipeline, or via an external service (Crowdin was the old upstream mechanism). This determines the tooling (see §7).
- [ ] Build HTML + PDF per language: `pkgutils.py docs-html <lang>` / `docs-pdf <lang>`.
- [ ] Wire the language dropdown (§4) to the per-language build output.
- [ ] Language-specific PDFs land on the PDF selection page (§4).

## 6. Phase 4 — Content Audit: novelWriter References

Requirement: novelWriter must appear only as the **basis/origin** of UmbraEdit, never as UmbraEdit's own documentation. Common (upstream-derived) docs are kept **with attribution to the original**.

- [ ] Scan all `.rst`, templates, and conf for `novelWriter`/`novelwriter` (currently 4 files: `umbra/index.rst`, `umbra/introduction/what-is-umbraedit.rst`, `umbra/introduction/coming-from-novelwriter.rst`, `umbra/credits-and-license.rst`).
- [ ] Reframe each mention as origin/basis (e.g., "built on the novelWriter foundation") rather than product documentation.
- [ ] Keep `coming-from-novelwriter.rst` as the dedicated transition page (it is intentionally about the rename).
- [ ] Ensure copied/common upstream docs retain the attribution notice (aligns with the existing `utils/umbra_attribution_audit.py`).
- [ ] Re-run the attribution + brand audits to confirm no regressions.

## 7. Phase 5 — Feature Screenshots with Annotations

Requirement: every visually-presented feature gets a captured screen image, with the relevant section **circled and given a number/letter identifier**, explained in the docs, and linked from the main feature documentation.

- [ ] **Source of images:** `/Volumes/1TB_APL_Storage/UmbraEdit/Images` (already holds `Main_screen1.png`, `Main_scrn_Scene1.png`, `UmbraEdit_MainScreen.png`, logos).
- [ ] **Capture process:** for each feature with UI, capture a screenshot.
  - Manual: OS/app screenshot per feature.
  - Optional automation: PyQt6 offscreen grab (`widget.grab()`) to capture specific windows deterministically in CI.
- [ ] **Annotation tooling:** add a small script (e.g., `utils/annotate_shot.py` using Pillow) that takes a screenshot + an annotation spec (region coordinates + label like `①`/`A`) and outputs a circled, numbered image. Keeps annotation consistent and reproducible.
- [ ] **Docs integration:**
  - Use the existing `umbra-shot` directive (or extend it) to embed annotated shots.
  - Each annotated region (number/letter) gets a matching explanation list beneath the image.
  - Link each explanation to the relevant main feature doc page.
- [ ] **Inventory:** produce a checklist of features needing shots (Main Window, Project Tree, Editor, Viewer, Novel Tree, Stats, Build, Settings, Voice Manager, etc.) and track completion.

## 8. Phase 6 — Build → Commit → Publish Automation

Requirement: "the build process updates the documentation with commits and publishes with updates."

- [ ] **Single docs pipeline** (GitHub Actions) that, on trigger:
  1. Builds HTML + PDF for all enabled languages.
  2. Runs content/brand/attribution audits.
  3. Publishes to the chosen target (§2 Option A: static host; or WordPress as today).
- [ ] **Commit-on-change:** when docs **source** changes (content edits, translations, images), commit and push so the published site reflects them.
  - Guard against loops: commit only on doc-source changes, not on every CI build; or commit to a dedicated docs branch / open a PR.
- [ ] **Monthly translation trigger:** when `MM` in the version changes, kick off the translation refresh (§5).
- [ ] **Version/release trigger:** on a `v*` tag, rebuild + publish docs pinned to that release (Release Version/Date reflect the tag).
- [ ] Keep the existing `docs-deploy.yml` working during the transition; retire or repurpose it once §2 is settled.

---

## 9. Suggested Sequencing & Effort

| Phase | Depends on | Approx. effort | Notes |
|-------|-----------|----------------|-------|
| 1 Foundation | — | S | Version bug, links, metadata, images |
| 2 Layout/header | Phase 1, §2 decision | M | Breadcrumbs, lang dropdown, PDF page |
| 3 i18n (10 langs) | Phase 2, §7 translation source | L | Monthly gate + tooling |
| 4 novelWriter audit | — | S–M | Content review + attribution |
| 5 Screenshots | Phase 1 | M–L (mostly manual) | Capture + annotation + inventory |
| 6 Automation | Phases 2–3 | M | CI pipeline + commit/publish |

Phases 1 and 4 can start immediately and independently. Phase 2 is gated on the §2 decision. Phase 5 (screenshots) is largely manual and can run in parallel once the image workflow is set.

---

## 10. Open Questions (need your answers before implementation)

1. **Architecture (§2):** Option A (static Sphinx site — recommended) or Option B (replicate in WordPress)? If A, where should it live — subdomain `docs.umbratools.com`, subpath `/edit/docs/` as static, or WordPress page linking to it?
2. **Language URLs (§4/§5):** Confirm the exact per-language URL scheme. Your note `https://umbratools.com/edit/docs/it -> https://umbratools.com/edit/{lang}` is ambiguous — do you want `/edit/docs/it/`, `/edit/it/`, or another pattern?
3. **Translation source (§5):** Who/what translates the strings — human translators, the Umbra Audio AI pipeline, or an external service (e.g., Crowdin)? This decides the tooling and the "Through Umbra Audio" i18n link.
4. **Release/Docs dates (§3):** Should "Release Date" come from the git tag date and "Docs Updated" from the build date (auto), or are these set manually?
5. **Screenshot capture (§7):** Manual screenshots, or invest in automated PyQt6 offscreen captures in CI?
6. **Images directory (§3):** Should `/Images` be committed into the repo (currently outside `docs/`), or synced into `docs/source/images/` at build time? (Repo must stay self-contained for CI builds.)

---

## 11. First Concrete Steps (once §2 + §10.1 are decided)

1. Fix `conf.py` version bug + add release metadata block (§3).
2. Update Useful Links in `index.rst` (§4).
3. Stand up the static docs build/publish path for the chosen target (§2/§8).
4. Add the 10 languages to `locales/config.toml` and generate `.po` scaffolding (§5).
5. Begin the novelWriter reference audit (§6) — no dependencies, can start now.