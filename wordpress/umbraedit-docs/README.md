# UmbraEdit Docs — WordPress Documentation Plugin

A self-contained WordPress plugin that gives UmbraEdit documentation a
novelwriter.io-style layout — top navbar, left navigation tree, breadcrumbs,
and content — rendered **inside WordPress** and independent of the active theme
(e.g. Frost).

## Why a plugin (not a theme change)

A theme is site-wide: switching to a custom theme would restyle the whole site
(homepage, books, blog). This plugin instead gives **only documentation pages**
their own layout, so the rest of the site (Frost) is untouched.

## Features

- **`docs` custom post type** — documentation pages live in their own content
  type with a parent/child hierarchy that forms the left navigation tree.
- **Standalone page template** — documentation pages render a complete,
  self-contained HTML document. The plugin does *not* use the theme's
  header/footer, so the layout looks the same under any theme.
- **Self-contained CSS** — all layout styling is bundled (`assets/docs.css`) and
  scoped to the docs layout. On documentation pages the plugin dequeues every
  other stylesheet, so theme CSS cannot leak in or break the layout.
- **REST-enabled** — the `docs` post type is exposed via the WordPress REST API
  so the Sphinx build can deploy content automatically.

## Requirements

- WordPress 5.0 or newer
- PHP 7.4 or newer

## Installation

1. In the WordPress admin, go to **Plugins → Add New → Upload Plugin**.
2. Upload `umbraedit-docs.zip` and click **Install Now**, then **Activate**.
3. Go to **Settings → Permalinks** and click **Save Changes** once (this flushes
   the rewrite rules so `/edit/docs/...` URLs resolve). Note: replacing an
   already-installed version does *not* re-run activation, so always save
   permalinks after uploading a new version that changes the slug.

After activation, a **Documentation** menu appears in the admin sidebar.

## File layout

```
umbraedit-docs/
├── umbraedit-docs.php       main plugin: registers `docs` CPT, enqueues assets,
│                            forces the standalone template, isolates styles
├── includes/nav-tree.php    builds the left-nav tree + breadcrumbs from the CPT
├── templates/single-docs.php  standalone page template (full HTML document)
├── assets/docs.css          the layout styling (scoped, self-contained)
└── README.md                this file
```

## Deploying documentation

Documentation content is pushed from the Sphinx build using
`utils/wp_deploy_docs.py`, which recreates the docs tree (parsed from the RST
toctrees) as `docs` posts over the REST API: one post per page, parent/child
sections forming the sidebar tree, `menu_order` preserving the toctree order.
Run it **after** this plugin is active (the `docs` post type must exist):

```bash
.venv/bin/python utils/wp_deploy_docs.py \
  --source dist_doc/html/en \
  --source-rst docs/source \
  --url https://umbratools.com/wp-json/wp/v2 \
  --user <wp-user> \
  --password <application-password> \
  [--dry-run] [--prune]
```

- `--dry-run` prints the tree that would be deployed without calling the API.
- `--prune` trashes `docs` posts that are no longer part of the built tree
  (renamed/moved pages from earlier deployments).

## Configuration (optional)

Define these constants in `wp-config.php` (before the "that's all, stop editing"
line), or via a must-use plugin:

- `UMBRAEDIT_DOCS_SLUG` — the URL slug for the docs post type (default `edit/docs`,
  so documentation is served at `/edit/docs/...`).
- `UMBRAEDIT_DOCS_GITHUB_URL` — the GitHub link shown in the navbar.

## Hooks

- `umbra_docs_navbar_actions` — fires in the navbar actions area (used later for
  the language dropdown and external links, once the translation pipeline lands).
- `umbra_docs_allowed_styles` — filter the list of style handles allowed to load
  on documentation pages.

## Roadmap

- **Language dropdown** — deferred until the Umbra Audio translation pipeline is
  identified.
- **Per-language PDF pages** — same dependency.

## License

GPL-3.0-or-later. Copyright (C) 2026 B.D. Murphy and UmbraEdit contributors.