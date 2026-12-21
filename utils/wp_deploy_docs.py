#!/usr/bin/env python3
"""UmbraEdit - Full WordPress Documentation Deployment.

This file is a part of UmbraEdit.

Copyright (C) 2026 B.D. Murphy and UmbraEdit contributors.

Deploys a built Sphinx HTML documentation tree to WordPress as a page
hierarchy. Unlike the single-page updater, this script:

  * Creates one WordPress page per HTML file (120+ pages).
  * Uploads every referenced image to the media library and rewrites
    the ``src`` attributes to the WordPress media URLs.
  * Rewrites internal ``.html`` links to the real WordPress page URLs
    using a two-pass strategy (create pages, collect URLs, then update
    pages with rewritten links).
  * Strips Sphinx theme chrome (navigation, search, scripts, styles).

Usage:
    python3 utils/wp_deploy_docs.py \
        --source dist_doc/html/en \
        --url https://umbratools.com/wp-json/wp/v2 \
        --user "$WP_USER" \
        --password "$WP_APP_PASSWORD" \
        --root-page-id 3979394 \
        [--dry-run]

The root page (``--root-page-id``) is the existing "Docs" page. All
documentation pages are created as children of it.
"""

from __future__ import annotations

import argparse
import html as html_module
import mimetypes
import re
import sys
import time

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
        self.session.headers.update({"User-Agent": "UmbraEdit-Docs-Deploy/2.0"})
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
    def get_page_by_id(self, page_id: int) -> dict:
        return self._json("GET", f"{self.post_type}/{page_id}")

    def find_page_by_slug(self, slug: str) -> dict | None:
        result = self._json("GET", self.post_type, params={"slug": slug, "per_page": 1})
        if isinstance(result, list) and result:
            return result[0]
        return None

    def create_page(self, title: str, content: str, slug: str, parent: int | None = None) -> dict:
        data: dict[str, object] = {
            "title": title,
            "content": content,
            "slug": slug,
            "status": "publish",
        }
        if parent is not None:
            data["parent"] = parent
        return self._json("POST", self.post_type, json=data)

    def update_page(self, page_id: int, title: str, content: str, slug: str, parent: int | None = None) -> dict:
        data: dict[str, object] = {"title": title, "content": content, "slug": slug}
        if parent is not None:
            data["parent"] = parent
        return self._json("POST", f"{self.post_type}/{page_id}", json=data)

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
# Content processing
# ---------------------------------------------------------------------------


def extract_title_and_body(page_html: str, fallback: str) -> tuple[str, str]:
    """Return (title, cleaned_body) from a Sphinx HTML page.

    Uses BeautifulSoup to locate the main article content and strip the
    pydata-sphinx-theme chrome (navigation, sidebar, search, scripts).
    """
    soup = BeautifulSoup(page_html, "html.parser")

    # --- Title -------------------------------------------------------------
    title = fallback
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
    if title == fallback:
        h1 = soup.find("h1")
        if h1:
            title = html_module.unescape(h1.get_text()).strip() or fallback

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

    body = content.decode_contents()
    # Collapse excess blank lines.
    body = re.sub(r"\n{3,}", "\n\n", body)
    return title, body.strip()


def slug_for_path(rel_path: Path, is_root: bool) -> str:
    """Build a unique, URL-friendly slug from a file's relative path."""
    if is_root:
        return "docs-home"
    parts = list(rel_path.with_suffix("").parts)
    # Drop a trailing "index" so directory indexes get the directory name.
    if parts and parts[-1] == "index":
        parts = parts[:-1]
    if not parts:
        return "docs-home"
    slug = "-".join(parts)
    slug = re.sub(r"[^a-z0-9-]+", "-", slug.lower())
    slug = re.sub(r"-{2,}", "-", slug).strip("-")
    return slug or "page"


def collect_html_pages(source_dir: Path) -> list[Path]:
    """Return all deployable HTML pages, sorted for stable ordering."""
    pages: list[Path] = []
    for path in sorted(source_dir.rglob("*.html")):
        if path.name in SKIP_NAMES:
            continue
        if SKIP_DIRS & set(path.relative_to(source_dir).parts[:-1]):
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


# ---------------------------------------------------------------------------
# Deployment
# ---------------------------------------------------------------------------


def deploy(
    source_dir: Path,
    wp_url: str,
    wp_user: str,
    wp_password: str,
    root_page_id: int,
    dry_run: bool = False,
) -> int:
    client = WordPressClient(wp_url, wp_user, wp_password)

    pages = collect_html_pages(source_dir)
    print(f"Found {len(pages)} HTML pages to deploy")

    root_rel = Path("index.html")
    is_root_page = lambda p: p.relative_to(source_dir) == root_rel  # noqa: E731

    # Build slug map and titles.
    page_meta: list[dict] = []
    for page in pages:
        rel = page.relative_to(source_dir)
        is_root = is_root_page(page)
        slug = slug_for_path(rel, is_root)
        title, _ = extract_title_and_body(page.read_text(encoding="utf-8", errors="ignore"), fallback=slug)
        page_meta.append({"path": page, "rel": rel, "slug": slug, "title": title, "is_root": is_root})

    # Ensure unique slugs.
    seen: dict[str, int] = {}
    for meta in page_meta:
        slug = meta["slug"]
        if slug in seen:
            seen[slug] += 1
            meta["slug"] = f"{slug}-{seen[slug]}"
        else:
            seen[slug] = 1

    if dry_run:
        print("\n=== DRY RUN: pages that would be created ===")
        for meta in page_meta:
            marker = " (UPDATE root)" if meta["is_root"] else ""
            print(f"  {meta['slug']:<50} <- {meta['rel']}{marker}")
        print(f"\nTotal: {len(page_meta)} pages")
        return 0

    # Verify the root page exists.
    root_page = client.get_page_by_id(root_page_id)
    print(f"Root page: '{root_page.get('title', {}).get('rendered')}' (id {root_page_id})")

    # -- Pass 0: upload images --------------------------------------------
    print("\n--- Uploading images ---")
    image_refs = collect_image_refs(source_dir, pages)
    image_map: dict[str, str] = {}
    for rel_path, file_path in image_refs.items():
        existing = client.find_media_by_filename(file_path.name)
        if existing:
            image_map[rel_path] = existing.get("source_url", "")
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

    # -- Pass 1: create/update pages, collect URL map ----------------------
    print("\n--- Pass 1: creating pages ---")
    # The root page keeps its existing slug and title so the /edit/docs URL
    # and the navigation menu entry are preserved.
    root_slug = root_page.get("slug", "docs")
    root_title = root_page.get("title", {}).get("rendered", "Docs")
    url_map: dict[str, str] = {}  # absolute resolved path -> wp url
    id_map: dict[str, int] = {}  # absolute resolved path -> page id
    for meta in page_meta:
        page: Path = meta["path"]
        html = page.read_text(encoding="utf-8", errors="ignore")
        title, body = extract_title_and_body(html, fallback=meta["title"])
        body = rewrite_images(body, image_map)

        abs_key = page.resolve().as_posix()
        is_root = meta["is_root"]
        slug = root_slug if is_root else meta["slug"]
        page_title = root_title if is_root else title
        try:
            if is_root:
                result = client.update_page(root_page_id, page_title, body, slug, parent=None)
                action = "updated"
            else:
                existing = client.find_page_by_slug(slug)
                if existing:
                    result = client.update_page(existing["id"], page_title, body, slug, parent=root_page_id)
                    action = "updated"
                else:
                    result = client.create_page(page_title, body, slug, parent=root_page_id)
                    action = "created"
            url_map[abs_key] = result.get("link", "")
            id_map[abs_key] = result.get("id", 0)
            print(f"  {action}: {slug}")
            time.sleep(WRITE_DELAY)
        except WordPressError as exc:
            print(f"  ::error::failed {slug}: {exc}")

    # -- Pass 2: rewrite links and update ---------------------------------
    print("\n--- Pass 2: rewriting links ---")
    for meta in page_meta:
        page: Path = meta["path"]
        abs_key = page.resolve().as_posix()
        if abs_key not in id_map:
            continue
        html = page.read_text(encoding="utf-8", errors="ignore")
        title, body = extract_title_and_body(html, fallback=meta["title"])
        body = rewrite_images(body, image_map)
        body = rewrite_links(body, url_map, page.parent.as_posix())
        is_root = meta["is_root"]
        slug = root_slug if is_root else meta["slug"]
        page_title = root_title if is_root else title
        try:
            client.update_page(id_map[abs_key], page_title, body, slug, parent=None if is_root else root_page_id)
            time.sleep(WRITE_DELAY)
        except WordPressError as exc:
            print(f"  ::error::failed link-rewrite {slug}: {exc}")
    print(f"Link rewriting complete for {len(id_map)} pages")

    print(f"\n=== Deployment complete: {len(url_map)} pages ===")
    print(f"Documentation root: {root_page.get('link', '')}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Deploy Sphinx docs to WordPress as a page tree")
    parser.add_argument("--source", required=True, help="Built HTML docs directory (e.g. dist_doc/html/en)")
    parser.add_argument("--url", required=True, help="WordPress REST API base URL")
    parser.add_argument("--user", required=True, help="WordPress username")
    parser.add_argument("--password", required=True, help="WordPress application password")
    parser.add_argument("--root-page-id", type=int, required=True, help="Existing 'Docs' page ID to use as parent")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be deployed without calling the API")
    args = parser.parse_args()

    source_dir = Path(args.source).resolve()
    if not source_dir.is_dir():
        print(f"::error::Source directory not found: {source_dir}")
        return 1
    if not (source_dir / "index.html").exists():
        print(f"::error::No index.html in {source_dir}")
        return 1

    try:
        return deploy(source_dir, args.url, args.user, args.password, args.root_page_id, args.dry_run)
    except WordPressError as exc:
        print(f"::error::Deployment failed: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
