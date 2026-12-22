#!/usr/bin/env python3
"""UmbraEdit - WordPress Documentation Deployment (CPT hierarchy).

This file is a part of UmbraEdit.

Copyright (C) 2026 B.D. Murphy and UmbraEdit contributors.

Deploys a built Sphinx HTML documentation tree into WordPress as a
hierarchy of ``docs`` custom post type entries, mirroring the Sphinx
toctree structure so the UmbraEdit Docs plugin can render it as a
novelwriter.io-style left navigation tree.

The tree is derived from the reStructuredText sources:

  * ``docs/source/index.rst``      — top-level sections (toctree captions)
  * ``docs/source/umbra/index.rst`` — Extended Manual sub-sections
  * every other built HTML page    — a child of its section/sub-section

Sections whose toctree entry resolves to a single ``index`` page (e.g.
"Extended Manual" -> ``umbra/index.html``) use that page as their
landing content. Sections without an index page get a synthetic landing
post whose body is a generated list of its child pages.

What the script does:

  * Creates/updates one WordPress ``docs`` post per HTML page, with the
    correct parent and ``menu_order`` (toctree order).
  * Uploads every referenced image to the media library and rewrites
    ``src`` attributes to the WordPress media URLs.
  * Rewrites internal ``.html`` links to the real WordPress URLs using
    a two-pass strategy (create pages, collect URLs, then update pages
    with rewritten links).
  * Strips Sphinx theme chrome (navigation, search, scripts, styles).
  * Optionally prunes (trashes) docs posts that are no longer part of
    the built tree (``--prune``).

Usage:
    .venv/bin/python utils/wp_deploy_docs.py \
        --source dist_doc/html/en \
        --source-rst docs/source \
        --url https://umbratools.com/wp-json/wp/v2 \
        --user "$WP_USER" \
        --password "$WP_APP_PASSWORD" \
        [--dry-run] [--prune]
"""

from __future__ import annotations

import argparse
import html as html_module
import mimetypes
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urljoin

import requests

from bs4 import BeautifulSoup

# Page types and files that are never deployed as content pages.
SKIP_NAMES = {
    "search.html",
    "genindex.html",
    "py-modindex.html",
    "404.html",
}

# Directories that never contain content pages.
SKIP_DIRS = {"_sources", "_static", "_images", "_sphinx_design_static"}

# Suffixes treated as media (uploaded to the library) rather than pages.
MEDIA_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico"}

# Rate-limit delay between API writes (seconds).
WRITE_DELAY = 0.25


class WordPressError(RuntimeError):
    """Raised when the WordPress API returns an error."""


class WordPressClient:
    """Minimal WordPress REST API client with retry and clear errors."""

    def __init__(
        self,
        base_url: str,
        user: str,
        password: str,
        timeout: int = 60,
        post_type: str = "docs",
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        # REST base for the content type. The UmbraEdit Docs plugin registers a
        # `docs` custom post type (REST base "docs"); fall back to "pages" for a
        # plain WordPress-page deployment.
        self.post_type = post_type
        self.session = requests.Session()
        self.session.auth = (user, password)
        self.session.headers.update({"User-Agent": "UmbraEdit-Docs-Deploy/3.0"})
        if "/wp-json" not in self.base_url:
            print(f"::warning::base_url '{self.base_url}' does not contain '/wp-json'. Is this the REST API endpoint?")

    def _url(self, endpoint: str) -> str:
        return urljoin(self.base_url + "/", endpoint.lstrip("/"))

    def _request(self, method: str, endpoint: str, **kwargs: object) -> requests.Response:
        url = self._url(endpoint)
        for attempt in (1, 2, 3):
            try:
                resp = self.session.request(method, url, timeout=self.timeout, **kwargs)
            except requests.RequestException as exc:
                if attempt == 3:
                    raise WordPressError(f"{method} {url} failed: {exc}") from exc
                time.sleep(2 * attempt)
                continue
            # Retry on server errors and rate limiting.
            if resp.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                retry_after = resp.headers.get("Retry-After")
                wait = int(retry_after) if retry_after and retry_after.isdigit() else 2 * attempt
                time.sleep(wait)
                continue
            return resp
        raise WordPressError(f"{method} {url} failed after retries")

    def _json(self, method: str, endpoint: str, **kwargs: object) -> object:
        resp = self._request(method, endpoint, **kwargs)
        if resp.status_code >= 400:
            body = resp.text[:300]
            raise WordPressError(f"{method} {endpoint} -> HTTP {resp.status_code}: {body}")
        try:
            return resp.json()
        except ValueError as exc:
            raise WordPressError(
                f"{method} {endpoint} returned non-JSON (Content-Type: "
                f"{resp.headers.get('Content-Type', '?')}). The --url is likely wrong."
            ) from exc

    # -- Content posts (docs CPT or pages) ----------------------------------
    def fetch_all_posts(self) -> list[dict]:
        """Return every post of the content type (paginated)."""
        posts: list[dict] = []
        page = 1
        while True:
            batch = self._json(
                "GET",
                self.post_type,
                params={"per_page": 100, "page": page},
            )
            if not isinstance(batch, list) or not batch:
                break
            posts.extend(batch)
            if len(batch) < 100:
                break
            page += 1
        return posts

    def get_page_by_id(self, page_id: int) -> dict:
        return self._json("GET", f"{self.post_type}/{page_id}")

    def create_page(
        self,
        title: str,
        content: str,
        slug: str,
        parent: int | None = None,
        menu_order: int = 0,
    ) -> dict:
        data: dict[str, object] = {
            "title": title,
            "content": content,
            "slug": slug,
            "status": "publish",
            "menu_order": menu_order,
            # Always send parent explicitly (0 = top level).
            "parent": parent or 0,
        }
        return self._json("POST", self.post_type, json=data)

    def update_page(
        self,
        page_id: int,
        title: str,
        content: str,
        slug: str,
        parent: int | None = None,
        menu_order: int = 0,
    ) -> dict:
        data: dict[str, object] = {
            "title": title,
            "content": content,
            "slug": slug,
            "menu_order": menu_order,
            # Always send parent explicitly: omitting it leaves the parent
            # unchanged, which would silently keep stale placements on
            # structural re-deploys. 0 moves the post to top level.
            "parent": parent or 0,
        }
        return self._json("POST", f"{self.post_type}/{page_id}", json=data)

    def trash_page(self, page_id: int) -> object:
        return self._json("DELETE", f"{self.post_type}/{page_id}")

    # -- Media ---------------------------------------------------------------
    def find_media_by_filename(self, filename: str) -> dict | None:
        result = self._json("GET", "media", params={"search": filename, "per_page": 20})
        if isinstance(result, list):
            for item in result:
                if item.get("slug") == Path(filename).stem:
                    return item
        return None

    def upload_media(self, file_path: Path) -> dict:
        mime, _ = mimetypes.guess_type(str(file_path))
        if not mime:
            mime = "application/octet-stream"
        with file_path.open("rb") as handle:
            files = {"file": (file_path.name, handle, mime)}
            return self._json("POST", "media", files=files)


# ---------------------------------------------------------------------------
# Documentation tree (parsed from the RST sources)
# ---------------------------------------------------------------------------


@dataclass
class DocNode:
    """One node of the documentation tree (page or section)."""

    title: str
    slug: str
    source: Path | None = None  # Built HTML file; None for synthetic sections.
    children: list[DocNode] = field(default_factory=list)
    menu_order: int = 0
    # Absolute resolved posix path of `source` (or "synthetic:<slug>"), used
    # as the key into the URL/id maps during deployment.
    key: str = ""

    @property
    def is_synthetic(self) -> bool:
        return self.source is None


def slugify(text: str) -> str:
    """Lowercase, hyphen-separated, URL-safe slug."""
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower())
    return re.sub(r"-{2,}", "-", slug).strip("-") or "page"


def parse_entry(line: str) -> tuple[str, str, bool]:
    """Parse one toctree entry line.

    Accepted forms: ``target``, ``Title <target>``, ``target <url>``.
    Returns (title, target, is_external).
    """
    match = re.match(r"^(.+?)\s*<([^>]+)>\s*$", line)
    if match:
        title, target = match.group(1).strip(), match.group(2).strip()
    else:
        title, target = line.strip(), line.strip()
    is_external = target.startswith(("http://", "https://", "mailto:"))
    return title, target, is_external


def parse_toctrees(rst_file: Path) -> list[tuple[str | None, list[tuple[str, str, bool]]]]:
    """Return every toctree in an RST file as (caption, entries).

    Entries are (title, target, is_external) tuples in source order.
    A caption of None means the toctree had no ``:caption:`` option.
    """
    try:
        lines = rst_file.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return []

    result: list[tuple[str | None, list[tuple[str, str, bool]]]] = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()
        if not stripped.startswith(".. toctree::"):
            i += 1
            continue
        base_indent = len(line) - len(line.lstrip())
        i += 1

        # Option block: indented lines starting with ':'.
        caption: str | None = None
        while i < n:
            raw = lines[i]
            entry_stripped = raw.strip()
            if not entry_stripped:
                i += 1
                continue
            indent = len(raw) - len(raw.lstrip())
            if indent > base_indent and entry_stripped.startswith(":"):
                if entry_stripped.startswith(":caption:"):
                    caption = entry_stripped[len(":caption:") :].strip()
                i += 1
                continue
            break

        # Entry block: indented, non-option lines.
        entries: list[tuple[str, str, bool]] = []
        while i < n:
            raw = lines[i]
            entry_stripped = raw.strip()
            if not entry_stripped:
                i += 1
                continue
            indent = len(raw) - len(raw.lstrip())
            if indent <= base_indent:
                break
            if entry_stripped.startswith(":"):
                i += 1
                continue
            entries.append(parse_entry(entry_stripped))
            i += 1

        result.append((caption, entries))
    return result


class TreeBuilder:
    """Builds the DocNode tree from the RST sources + built HTML."""

    def __init__(self, source_rst_dir: Path, source_html_dir: Path) -> None:
        self.rst_dir = source_rst_dir.resolve()
        self.html_dir = source_html_dir.resolve()
        self.warnings: list[str] = []
        self.resolved: set[str] = set()  # resolved html paths claimed by the tree

    def resolve_html(self, rst_file: Path, target: str) -> Path | None:
        """Map a toctree target (relative to the RST file) to built HTML."""
        if target == "self":
            return rst_file.parent / "index.html" if rst_file.name == "index.rst" else None
        try:
            rel = (rst_file.parent / target).resolve().relative_to(self.rst_dir)
        except (ValueError, OSError):
            return None
        html_path = self.html_dir / rel.with_suffix(".html")
        return html_path if html_path.is_file() else None

    def rst_for_html(self, html_path: Path) -> Path | None:
        """Map a built HTML file back to its RST source."""
        try:
            rel = html_path.resolve().relative_to(self.html_dir)
        except ValueError:
            return None
        return self.rst_dir / rel.with_suffix(".rst")

    def page_node(self, html_path: Path, fallback_title: str) -> DocNode:
        title, _ = extract_title_and_body(
            html_path.read_text(encoding="utf-8", errors="ignore"),
            fallback=fallback_title,
        )
        key = html_path.resolve().as_posix()
        self.resolved.add(key)
        return DocNode(title=title, slug=slugify(html_path.stem), source=html_path, key=key)

    def section_node(
        self,
        caption: str,
        entries: list[tuple[str, str, bool]],
        rst_file: Path,
    ) -> DocNode:
        """Build a section node from one captioned toctree.

        If the toctree holds exactly one entry and it resolves to an
        ``index`` page, that page becomes the section landing content and
        the section's RST toctrees expand into sub-sections. Otherwise the
        section is synthetic and its entries become child pages.
        """
        node = DocNode(title=caption, slug=slugify(caption), key=f"synthetic:{slugify(caption)}")

        landing: Path | None = None
        pages: list[DocNode] = []
        for _title, target, is_external in entries:
            if is_external:
                continue  # External links belong in the navbar, not the tree.
            html_path = self.resolve_html(rst_file, target)
            if html_path is None:
                self.warnings.append(f"toctree entry not built, skipped: {target} (in {rst_file.name})")
                continue
            if landing is None and len(entries) == 1 and html_path.stem == "index":
                landing = html_path
            else:
                pages.append(self.page_node(html_path, fallback_title=target))

        if landing is not None:
            # Landing-backed sections take the landing page's own title
            # (e.g. "UmbraEdit Manual"), falling back to the toctree caption
            # (e.g. "Extended Manual") when the page has no usable title.
            landing_title, _ = extract_title_and_body(
                landing.read_text(encoding="utf-8", errors="ignore"),
                fallback=caption,
            )
            node.title = landing_title
            node.source = landing
            node.key = landing.resolve().as_posix()
            self.resolved.add(node.key)

            # Expand sub-sections from the landing page's RST toctrees.
            sub_rst = self.rst_for_html(landing)
            if sub_rst is not None and sub_rst.is_file():
                for sub_caption, sub_entries in parse_toctrees(sub_rst):
                    if sub_caption is None:
                        if sub_entries:
                            self.warnings.append(f"uncaptioned toctree in {sub_rst.name} skipped")
                        continue
                    node.children.append(self.section_node(sub_caption, sub_entries, sub_rst))
        else:
            node.children = pages
        return node

    def build(self) -> DocNode:
        """Build the full tree rooted at the Sphinx index page."""
        root_html = self.html_dir / "index.html"
        root_rst = self.rst_dir / "index.rst"
        if not root_html.is_file():
            raise WordPressError(f"No index.html in {self.html_dir}")

        root_title, _ = extract_title_and_body(
            root_html.read_text(encoding="utf-8", errors="ignore"),
            fallback="Documentation",
        )
        root = DocNode(title=root_title, slug="user-guide", source=root_html, key=root_html.resolve().as_posix())
        self.resolved.add(root.key)

        if root_rst.is_file():
            for caption, entries in parse_toctrees(root_rst):
                if caption is None:
                    continue  # Hidden utility toctrees (self, external links).
                root.children.append(self.section_node(caption, entries, root_rst))
        else:
            self.warnings.append(f"No root RST at {root_rst}; deploying the index page only")

        self.attach_orphans(root)
        return root

    def attach_orphans(self, root: DocNode) -> None:
        """Attach built pages no toctree claimed, grouped under the root."""
        orphans = [
            path
            for path in collect_html_pages(self.html_dir)
            if path.resolve().as_posix() not in self.resolved
        ]
        if not orphans:
            return
        names = ", ".join(path.name for path in orphans[:8])
        self.warnings.append(f"{len(orphans)} built page(s) not referenced by any toctree, attached to top level: {names}")
        for path in orphans:
            root.children.append(self.page_node(path, fallback_title=path.stem))


# ---------------------------------------------------------------------------
# Content processing
# ---------------------------------------------------------------------------


def extract_title_and_body(page_html: str, fallback: str) -> tuple[str, str]:
    """Return (title, cleaned_body) from a Sphinx HTML page.

    Uses BeautifulSoup to locate the main article content and strip the
    pydata-sphinx-theme chrome (navigation, sidebar, search, scripts).
    """
    soup = BeautifulSoup(page_html, "html.parser")

    # --- Title -------------------------------------------------------------
    # Only fall back to the H1 when the <title> tag produced nothing usable.
    # Do NOT compare the result against `fallback`: callers pass an already
    # extracted title as the fallback, so `title == fallback` would fire the
    # H1 path and append the pydata headerlink anchor ("#") to every title.
    title: str | None = None
    if soup.title and soup.title.string:
        raw = html_module.unescape(soup.title.string).strip()
        # Strip trailing "— Umbratools.com", "— UmbraEdit", or "— Version ..."
        # suffixes. The en/em dash characters are intentional in the class.
        raw = re.split(
            r"\s*[—–-]\s*(?:Umbratools\.com|UmbraEdit|Version)\b.*",  # noqa: RUF001
            raw,
            maxsplit=1,
        )[0].strip()
        if raw:
            title = raw
    if title is None:
        h1 = soup.find("h1")
        if h1:
            for anchor in h1.select("a.headerlink, a[class*='headerlink']"):
                anchor.decompose()
            title = html_module.unescape(h1.get_text()).strip() or None
    if not title:
        title = fallback

    # --- Body: isolate the main article content ----------------------------
    # pydata-sphinx-theme puts the page content in <article class="bd-article">.
    content = soup.find("article", class_="bd-article")
    if content is None:
        content = soup.find("div", class_="bd-content")
    if content is None:
        content = soup.find("main")
    if content is None:
        content = soup.body if soup.body else soup

    # Remove theme chrome and non-content elements from the isolated content.
    chrome_selectors = [
        "script",
        "style",
        "noscript",
        "nav",
        "header",
        "footer",
        "aside",
        "dialog",
        "form.bd-search",
        '[id^="pst-"]',
        '[class*="skip-link"]',
        '[class*="back-to-top"]',
        '[class*="scroll-pixel-helper"]',
        '[class*="sidebar"]',
        '[class*="abotoolbar"]',
        '[class*="article__tools"]',
        '[class*="version-select"]',
        '[class*="edit-this-page"]',
        '[class*="related"]',
        '[class*="bd-header"]',
        '[class*="bd-sidebar"]',
    ]
    for selector in chrome_selectors:
        for tag in content.select(selector):
            tag.decompose()

    # Strip pydata-sphinx-theme headerlink anchors ("#" after each heading);
    # they are theme chrome, not content, and render as stray "#" glyphs.
    for tag in content.select("a.headerlink, a[class*='headerlink']"):
        tag.decompose()

    body = content.decode_contents()
    # Collapse excess blank lines.
    body = re.sub(r"\n{3,}", "\n\n", body)
    return title, body.strip()


def collect_html_pages(source_dir: Path) -> list[Path]:
    """Return all deployable HTML pages, sorted for stable ordering.

    SKIP_NAMES only applies at the build root: Sphinx generates search.html
    and genindex.html there, but nested pages may legitimately carry those
    names (e.g. umbra/writing/search.html is real content).
    """
    pages: list[Path] = []
    for path in sorted(source_dir.rglob("*.html")):
        rel = path.relative_to(source_dir)
        if path.name in SKIP_NAMES and len(rel.parts) == 1:
            continue
        if SKIP_DIRS & set(rel.parts[:-1]):
            continue
        pages.append(path)
    return pages


def collect_image_refs(source_dir: Path, pages: list[Path]) -> dict[str, Path]:
    """Map every relative image path referenced in the pages to its file."""
    refs: dict[str, Path] = {}
    pattern = re.compile(r'(?:src|href)="([^"]+\.(?:png|jpg|jpeg|gif|svg|webp|ico))"', re.IGNORECASE)
    for page in pages:
        html = page.read_text(encoding="utf-8", errors="ignore")
        for match in pattern.findall(html):
            if match.startswith(("http://", "https://", "data:")):
                continue
            # Resolve relative to the page's directory.
            resolved = (page.parent / match).resolve()
            try:
                resolved.relative_to(source_dir.resolve())
            except ValueError:
                continue
            if resolved.is_file():
                refs[match] = resolved
    return refs


def rewrite_images(body: str, image_map: dict[str, str]) -> str:
    """Replace relative image src/href with WordPress media URLs."""

    def replace(match: re.Match[str]) -> str:
        attr, path = match.group(1), match.group(3)
        if path in image_map:
            return f'{attr}="{image_map[path]}"'
        return match.group(0)

    return re.sub(r'(src|href)=(")([^"]+\.(?:png|jpg|jpeg|gif|svg|webp|ico))"', replace, body, flags=re.IGNORECASE)


def rewrite_links(body: str, url_map: dict[str, str], page_dir: str) -> str:
    """Rewrite internal .html links to WordPress URLs using exact path matching."""

    def replace(match: re.Match[str]) -> str:
        attr, path = match.group(1), match.group(3)
        if path.startswith(("http://", "https://", "#", "mailto:", "tel:")):
            return match.group(0)
        # Split off any anchor/query so we resolve only the file path.
        clean = re.split(r"[#?]", path, maxsplit=1)[0]
        if not clean.endswith(".html"):
            return match.group(0)
        anchor = path[len(clean) :]
        target = (Path(page_dir) / clean).resolve()
        url = url_map.get(target.as_posix())
        if url:
            return f'{attr}="{url}{anchor}"'
        return match.group(0)

    return re.sub(r'(href)=(")([^"]+)"', replace, body)


def synthetic_section_body(node: DocNode, url_map: dict[str, str]) -> str:
    """Generate the landing-page body for a synthetic section: a child list."""
    items = []
    for child in node.children:
        url = url_map.get(child.key, "")
        if url:
            items.append(f'<li><a href="{html_module.escape(url, quote=True)}">{html_module.escape(child.title)}</a></li>')
        else:
            items.append(f"<li>{html_module.escape(child.title)}</li>")
    if not items:
        return ""
    lines = [f"<p>Pages in the {html_module.escape(node.title)} section:</p>", "<ul>"]
    lines.extend(items)
    lines.append("</ul>")
    return "\n".join(lines)


def assign_unique_slugs(root: DocNode) -> None:
    """Ensure sibling slugs are unique (WordPress allows the same slug under
    different parents; within one parent we append -2, -3, ...)."""
    """Walk the tree and make sibling slugs unique."""

    def walk(node: DocNode) -> None:
        seen: dict[str, int] = {}
        for child in node.children:
            slug = child.slug
            if slug in seen:
                seen[slug] += 1
                child.slug = f"{slug}-{seen[slug]}"
            else:
                seen[slug] = 1
            walk(child)

    walk(root)


def count_nodes(node: DocNode) -> int:
    return 1 + sum(count_nodes(child) for child in node.children)


def print_tree(node: DocNode, base: Path | None = None, indent: int = 0, actions: dict[int, str] | None = None) -> None:
    prefix = "  " * indent
    kind = "section" if node.is_synthetic else "page"
    if node.source is None:
        source = "(synthetic)"
    elif base is not None:
        try:
            source = str(node.source.relative_to(base))
        except ValueError:
            source = str(node.source)
    else:
        source = node.source.name
    order = f" [order {node.menu_order}]" if node.menu_order else ""
    action = f" -> {actions[id(node)]}" if actions and id(node) in actions else ""
    print(f"{prefix}- ({kind}) {node.title!r} slug={node.slug}{order}{action}  src={source}")
    for child in node.children:
        print_tree(child, base, indent + 1, actions)


# ---------------------------------------------------------------------------
# Deployment
# ---------------------------------------------------------------------------


def deploy(
    source_dir: Path,
    source_rst_dir: Path,
    wp_url: str,
    wp_user: str,
    wp_password: str,
    dry_run: bool = False,
    prune: bool = False,
) -> int:
    builder = TreeBuilder(source_rst_dir, source_dir)
    root = builder.build()
    assign_unique_slugs(root)

    # Assign menu_order: toctree order, 10-step gaps for future inserts.
    def order_tree(node: DocNode, order: int) -> None:
        node.menu_order = order
        for index, child in enumerate(node.children):
            order_tree(child, (index + 1) * 10)

    order_tree(root, 0)

    nodes = list(iter_nodes(root))
    total = len(nodes)
    synthetic = sum(1 for node, _depth in nodes if node.is_synthetic)
    print(f"Documentation tree: {total} nodes ({synthetic} synthetic sections, {total - synthetic} content pages)")
    for warning in builder.warnings:
        print(f"  ::warning:: {warning}")

    if dry_run:
        print("\n=== DRY RUN: tree that would be deployed ===")
        print_tree(root, base=source_dir)
        print(f"\nTotal: {total} nodes")
        return 0

    client = WordPressClient(wp_url, wp_user, wp_password)

    # Existing posts keyed by (slug, parent) for create-vs-update decisions.
    existing = client.fetch_all_posts()
    existing_map: dict[tuple[str, int], dict] = {}
    for post in existing:
        parent = post.get("parent") or 0
        existing_map[(post.get("slug", ""), parent)] = post
    print(f"Found {len(existing)} existing {client.post_type} posts")

    # -- Pass 0: upload images --------------------------------------------
    pages = collect_html_pages(source_dir)
    print("\n--- Uploading images ---")
    image_refs = collect_image_refs(source_dir, pages)
    image_map: dict[str, str] = {}
    for rel_path, file_path in image_refs.items():
        found = client.find_media_by_filename(file_path.name)
        if found:
            image_map[rel_path] = found.get("source_url", "")
            print(f"  reuse: {rel_path}")
        else:
            try:
                result = client.upload_media(file_path)
                image_map[rel_path] = result.get("source_url", "")
                print(f"  uploaded: {rel_path}")
                time.sleep(WRITE_DELAY)
            except WordPressError as exc:
                print(f"  ::warning::failed to upload {rel_path}: {exc}")
    print(f"Uploaded/reused {len(image_map)} images")

    # -- Pass 1: create/update the tree structure ---------------------------
    print("\n--- Pass 1: creating pages ---")
    url_map: dict[str, str] = {}  # node key -> wp url
    id_map: dict[str, int] = {}  # node key -> post id
    actions: dict[int, str] = {}  # id(node) -> created/updated (for reporting)

    def upsert(node: DocNode, parent_id: int | None, recurse: bool = True) -> None:
        if node.source is not None:
            html = node.source.read_text(encoding="utf-8", errors="ignore")
            title, body = extract_title_and_body(html, fallback=node.title)
            body = rewrite_images(body, image_map)
        else:
            title = node.title
            body = ""  # Synthetic sections get generated content in pass 2.

        parent_key = parent_id or 0
        found = existing_map.get((node.slug, parent_key))
        try:
            if found:
                result = client.update_page(found["id"], title, body, node.slug, parent=parent_id, menu_order=node.menu_order)
                actions[id(node)] = "updated"
            else:
                result = client.create_page(title, body, node.slug, parent=parent_id, menu_order=node.menu_order)
                actions[id(node)] = "created"
            url_map[node.key] = result.get("link", "")
            id_map[node.key] = result.get("id", 0)
            print(f"  {actions[id(node)]}: {node.slug}")
            time.sleep(WRITE_DELAY)
        except WordPressError as exc:
            print(f"  ::error::failed {node.slug}: {exc}")
            return

        if recurse:
            for child in node.children:
                upsert(child, result.get("id"))

    # The docs home (root) and the top-level sections are all deployed at
    # parent=0: sections must NOT nest under the home post, or every docs URL
    # would carry the home slug (/edit/docs/user-guide/extended-manual/...).
    # The sidebar hides the home post; the navbar brand and the "Docs"
    # breadcrumb link to it instead.
    upsert(root, None, recurse=False)
    for child in root.children:
        upsert(child, None)
    print(f"Pass 1 complete: {len(id_map)} pages in place")

    # -- Pass 2: rewrite links, generate synthetic landing content ----------
    print("\n--- Pass 2: rewriting links ---")
    rewritten = 0
    failed = 0

    def finalize(node: DocNode) -> None:
        nonlocal rewritten, failed
        post_id = id_map.get(node.key)
        if post_id:
            if node.source is not None:
                html = node.source.read_text(encoding="utf-8", errors="ignore")
                title, body = extract_title_and_body(html, fallback=node.title)
                body = rewrite_images(body, image_map)
                body = rewrite_links(body, url_map, node.source.parent.as_posix())
            else:
                title = node.title
                body = synthetic_section_body(node, url_map)
            try:
                client.update_page(post_id, title, body, node.slug, parent=parent_of(node), menu_order=node.menu_order)
                rewritten += 1
                time.sleep(WRITE_DELAY)
            except WordPressError as exc:
                failed += 1
                print(f"  ::error::failed link-rewrite {node.slug}: {exc}")
        for child in node.children:
            finalize(child)

    # Parent lookup for pass 2 (parents were resolved during pass 1). The
    # root and its children (sections) are top level; deeper nodes hang off
    # their real parents, mirroring the pass-1 upsert traversal.
    parent_id_of: dict[str, int | None] = {}

    def map_parents(node: DocNode, parent_id: int | None, recurse: bool = True) -> None:
        parent_id_of[node.key] = parent_id
        if recurse:
            for child in node.children:
                map_parents(child, id_map.get(node.key))

    map_parents(root, None, recurse=False)
    for child in root.children:
        map_parents(child, None)

    def parent_of(node: DocNode) -> int | None:
        return parent_id_of.get(node.key)

    finalize(root)
    print(f"Link rewriting complete: {rewritten} pages updated, {failed} failed")

    # -- Optional prune ------------------------------------------------------
    if prune:
        keep = set(id_map.values())
        print("\n--- Pruning stale docs posts ---")
        pruned = 0
        for post in client.fetch_all_posts():
            if post.get("id") in keep:
                continue
            try:
                client.trash_page(post["id"])
                print(f"  trashed: {post.get('slug')} (id {post['id']})")
                pruned += 1
                time.sleep(WRITE_DELAY)
            except WordPressError as exc:
                print(f"  ::warning::could not trash {post.get('slug')}: {exc}")
        print(f"Pruned {pruned} stale posts")

    print(f"\n=== Deployment complete: {len(url_map)} nodes ===")
    print(f"Documentation home: {url_map.get(root.key, '?')}")
    if failed:
        return 1
    return 0


def iter_nodes(node: DocNode):
    """Yield (node, depth) pairs, depth-first in menu order."""
    yield node, 0
    for child in node.children:
        yield from iter_nodes(child)


def main() -> int:
    parser = argparse.ArgumentParser(description="Deploy Sphinx docs to WordPress as a docs-CPT tree")
    parser.add_argument("--source", required=True, help="Built HTML docs directory (e.g. dist_doc/html/en)")
    parser.add_argument("--source-rst", default="docs/source", help="RST sources directory (default: docs/source)")
    parser.add_argument("--url", required=True, help="WordPress REST API base URL")
    parser.add_argument("--user", required=True, help="WordPress username")
    parser.add_argument("--password", required=True, help="WordPress application password")
    parser.add_argument("--dry-run", action="store_true", help="Show the tree without calling the API")
    parser.add_argument("--prune", action="store_true", help="Trash docs posts not part of the deployed tree")
    args = parser.parse_args()

    source_dir = Path(args.source).resolve()
    if not source_dir.is_dir():
        print(f"::error::Source directory not found: {source_dir}")
        return 1
    if not (source_dir / "index.html").exists():
        print(f"::error::No index.html in {source_dir}")
        return 1
    source_rst_dir = Path(args.source_rst).resolve()
    if not source_rst_dir.is_dir():
        print(f"::error::RST source directory not found: {source_rst_dir}")
        return 1

    try:
        return deploy(source_dir, source_rst_dir, args.url, args.user, args.password, args.dry_run, args.prune)
    except WordPressError as exc:
        print(f"::error::Deployment failed: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
