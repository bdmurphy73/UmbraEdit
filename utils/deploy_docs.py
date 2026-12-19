#!/usr/bin/env python3
"""UmbraEdit - WordPress Documentation Deployment.

This file is a part of UmbraEdit.

Copyright (C) 2026 B.D. Murphy and UmbraEdit contributors.

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful, but
WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program. If not, see <https://www.gnu.org/licenses/>.
"""

from __future__ import annotations

import argparse
import mimetypes
import os
import re
import sys
import time

from pathlib import Path
from urllib.parse import urljoin

import requests

# Files and directories to skip
SKIP_PATHS = {
    ".buildinfo",
    "objects.inv",
    "searchindex.js",
    "search.html",
    "genindex.html",
    "py-modindex.html",
    "404.html",
}

# Files that are not content pages
NON_CONTENT_SUFFIXES = {
    ".js",
    ".css",
    ".map",
    ".woff",
    ".woff2",
    ".ttf",
    ".eot",
    ".svg",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".ico",
}

# Menu order mapping (lower = appears first)
MENU_ORDER = {
    "index": 0,
    "usage-introduction": 10,
    "usage-organising_project": 20,
    "usage-chapters_and_scenes": 30,
    "usage-basic_formatting": 40,
    "usage-comments": 50,
    "usage-tags_and_references": 60,
    "usage-alignment_and_indent": 70,
    "usage-advanced_formatting": 80,
    "usage-front_back_matter": 90,
    "usage-howto": 100,
    "user_interface-main_window": 200,
    "user_interface-projects": 210,
    "user_interface-editor_viewer": 220,
    "user_interface-split_and_merge": 230,
    "user_interface-manuscript": 240,
    "user_interface-formatting": 250,
    "user_interface-statistics": 260,
    "features-dialogue": 300,
    "features-story_comments": 310,
    "features-shortcuts": 320,
    "features-vim_mode": 330,
    "more-counting": 400,
    "more-typography": 410,
    "more-dictionaries": 420,
    "more-customise": 430,
    "more-handling_errors": 440,
    "more-project_format": 450,
    "technical-locations": 500,
    "technical-storage": 510,
    "technical-source": 520,
    "technical-tests": 530,
}


PDF_LINK_TEMPLATE = (
    '<div class="pdf-download-banner" style="background: #f0f0f0; border: 1px solid #ddd; '
    "padding: 12px 20px; margin: 16px 0; border-radius: 4px; display: flex; "
    'align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px;">'
    '<span style="font-weight: 500; color: #333;">📖 <strong>Download PDF Manual:</strong> '
    '<a href="{pdf_url}" style="color: #0073aa; text-decoration: none;">PDF Version</a> '
    '— <a href="{html_url}" style="color: #0073aa; text-decoration: none;">HTML Version</a></span>'
    '<a href="{pdf_url}" class="button button-primary" style="background: #0073aa; color: white; '
    'padding: 8px 16px; border-radius: 4px; text-decoration: none; font-weight: 500;">'
    "Download PDF</a>"
    "</div>"
)


class WordPressClient:
    """WordPress REST API client."""

    def __init__(self, base_url: str, user: str, password: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.auth = (user, password)
        self.session = requests.Session()
        self.session.auth = self.auth
        self.session.headers.update({"User-Agent": "UmbraEdit-Docs-Deploy/1.0"})

        print(f"::debug::WordPressClient initialized with base_url: {self.base_url}")

        # Validate that the URL looks like a REST API endpoint
        if not ("/wp-json/wp/v2" in self.base_url or "/wp-json/wp-rest-api/v2" in self.base_url):
            msg = (
                "::warning::WP_URL may be incorrect. Expected REST API endpoint "
                f"like 'https://site.com/wp-json/wp/v2', got '{self.base_url}'"
            )
            print(msg)

    def _request(
        self,
        method: str,
        endpoint: str,
        **kwargs: object,
    ) -> requests.Response:
        url = urljoin(self.base_url + "/", endpoint.lstrip("/"))
        resp = self.session.request(method, url, timeout=60, **kwargs)
        resp.raise_for_status()
        return resp

    def _request_json(
        self,
        method: str,
        endpoint: str,
        **kwargs: object,
    ) -> dict:
        """Make a request and parse JSON response, with better error handling."""
        url = urljoin(self.base_url + "/", endpoint.lstrip("/"))
        print(f"::debug::Requesting {method} {url}")
        print(f"::debug::Auth user: {self.auth[0]}")
        resp = self.session.request(method, url, timeout=60, **kwargs)
        print(f"::debug::Response status: {resp.status_code}")
        print(f"::debug::Response headers: {dict(resp.headers)}")
        resp.raise_for_status()
        try:
            return resp.json()
        except requests.exceptions.JSONDecodeError:
            # The response is likely HTML (error page) instead of JSON
            # This usually means the REST API endpoint is wrong
            content_type = resp.headers.get("Content-Type", "")
            print(f"::error::Expected JSON response but got {content_type}")
            print(f"::error::Request URL: {url}")
            print(f"::error::Response URL: {resp.url}")
            print(f"::error::Base URL configured: {self.base_url}")
            print(f"::error::Response preview: {resp.text[:500]}")
            msg = (
                "::error::Check that WP_URL is set to the REST API endpoint "
                "(e.g., 'https://site.com/wp-json/wp/v2'), not the site URL"
            )
            print(msg)
            raise

    def get_pages(self, search: str | None = None, per_page: int = 100) -> list[dict]:
        """Get all pages, optionally filtered by search."""
        params: dict[str, object] = {"per_page": per_page, "status": "publish,draft"}
        if search:
            params["search"] = search
        pages = []
        page = 1
        while True:
            params["page"] = page
            batch = self._request_json("GET", "pages", params=params)
            if not batch:
                break
            pages.extend(batch)
            if len(batch) < per_page:
                break
            page += 1
        return pages

    def get_media(self, search: str | None = None, per_page: int = 100) -> list[dict]:
        """Get media library items."""
        params: dict[str, object] = {"per_page": per_page}
        if search:
            params["search"] = search
        media = []
        page = 1
        while True:
            params["page"] = page
            batch = self._request_json("GET", "media", params=params)
            if not batch:
                break
            media.extend(batch)
            if len(batch) < per_page:
                break
            page += 1
        return media

    def upload_media(self, file_path: Path, title: str | None = None) -> dict:
        """Upload a media file."""
        mime_type, _ = mimetypes.guess_type(str(file_path))
        if not mime_type:
            mime_type = "application/octet-stream"

        with file_path.open("rb") as f:
            files = {"file": (file_path.name, f, mime_type)}
            data: dict[str, str] = {}
            if title:
                data["title"] = title
            self._request("POST", "media", files=files, data=data)
        return self._request_json("POST", "media", files=files, data=data)

    def create_page(
        self,
        title: str,
        content: str,
        slug: str,
        parent: int | None = None,
        menu_order: int = 0,
    ) -> dict:
        """Create a new page."""
        data: dict[str, object] = {
            "title": title,
            "content": content,
            "slug": slug,
            "status": "publish",
            "menu_order": menu_order,
        }
        if parent:
            data["parent"] = parent
        return self._request_json("POST", "pages", json=data)

    def update_page(
        self,
        page_id: int,
        title: str,
        content: str,
        slug: str,
        parent: int | None = None,
        menu_order: int = 0,
    ) -> dict:
        """Update an existing page."""
        data: dict[str, object] = {
            "title": title,
            "content": content,
            "slug": slug,
            "menu_order": menu_order,
        }
        if parent is not None:
            data["parent"] = parent
        return self._request_json("POST", f"pages/{page_id}", json=data)

    def delete_page(self, page_id: int, force: bool = True) -> dict:
        """Delete a page."""
        return self._request_json("DELETE", f"pages/{page_id}", params={"force": force})


def slugify(text: str) -> str:
    """Convert text to a URL-friendly slug."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def html_to_wp_content(html: str, base_url: str) -> str:
    """Convert Sphinx HTML to WordPress block editor (Gutenberg) compatible HTML."""
    # Remove Sphinx-specific elements
    html = re.sub(r'<div class="sphinxsidebar".*?</div>\s*</div>', "", html, flags=re.DOTALL)
    html = re.sub(r'<div class="related".*?</div>', "", html, flags=re.DOTALL)
    html = re.sub(r'<div class="footer".*?</div>', "", html, flags=re.DOTALL)
    html = re.sub(r'<div class="document".*?>', "<div>", html, flags=re.DOTALL)
    html = re.sub(r'<div class="documentwrapper">', "", html)
    html = re.sub(r'<div class="bodywrapper">', "", html)
    html = re.sub(r'<div class="body" role="main">', "<div>", html)
    html = re.sub(r"</div>\s*</div>\s*</div>\s*$", "</div>", html, flags=re.DOTALL)

    # Fix internal links to be relative to the WordPress site
    def fix_link(match: re.Match[str]) -> str:
        href = match.group(1)
        if href.startswith(("http://", "https://", "#", "mailto:", "tel:")):
            return match.group(0)
        href = href.replace(".html", "")
        if href.startswith("../"):
            href = href[3:]
        return f'href="{base_url.rstrip("/")}/{href}"'

    html = re.sub(r'href="([^"]*)"', fix_link, html)

    # Fix image sources
    def fix_img(match: re.Match[str]) -> str:
        src = match.group(1)
        if src.startswith(("http://", "https://", "data:")):
            return match.group(0)
        return f'src="{base_url.rstrip("/")}/{src}"'

    html = re.sub(r'src="([^"]*)"', fix_img, html)

    return html.strip()


def extract_title_and_content(html: str) -> tuple[str, str]:
    """Extract the main title and content from Sphinx HTML."""
    h1_match = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.DOTALL)
    title = h1_match.group(1).strip() if h1_match else "Untitled"
    title = re.sub(r"<[^>]+>", "", title)

    content_match = re.search(r'<div class="section" id="[^"]*">(.*?)</div>\s*$', html, re.DOTALL)
    if not content_match:
        content_match = re.search(r'<div class="body"[^>]*>(.*?)</div>\s*$', html, re.DOTALL)
    if not content_match:
        content_match = re.search(r"<main[^>]*>(.*?)</main>", html, re.DOTALL)
    if not content_match:
        if h1_match:
            content = html[h1_match.end() :]
        else:
            content = html
    else:
        content = content_match.group(1)

    return title, content


def should_process_file(path: Path, source_root: Path) -> bool:
    """Check if a file should be processed as a content page."""
    if path.name in SKIP_PATHS:
        return False
    if path.suffix.lower() in NON_CONTENT_SUFFIXES:
        return False
    return path.suffix.lower() == ".html"


def get_page_slug(path: Path, source_root: Path) -> str:
    """Get the WordPress slug for a page."""
    rel = path.relative_to(source_root)
    if rel.name == "index.html":
        if len(rel.parts) == 1:
            return "documentation"
        return rel.parent.name
    return rel.with_suffix("").as_posix().replace("/", "-")


def get_parent_slug(path: Path, source_root: Path) -> str | None:
    """Get the parent page slug for hierarchy."""
    rel = path.relative_to(source_root)
    if len(rel.parts) <= 1:
        return None
    parent = rel.parent
    if parent.name == "index.html":
        parent = parent.parent
    return parent.as_posix().replace("/", "-")


def find_page_by_slug(client: WordPressClient, slug: str) -> dict | None:
    """Find a page by slug."""
    pages = client.get_pages(search=slug)
    for page in pages:
        if page.get("slug") == slug:
            return page
    return None


def find_media_by_filename(client: WordPressClient, filename: str) -> dict | None:
    """Find media by filename."""
    media = client.get_media(search=filename)
    for item in media:
        if item.get("slug") == filename.rsplit(".", 1)[0] or item.get("title", {}).get("rendered") == filename:
            return item
    return None


def deploy_docs(
    source_dir: Path,
    wp_url: str,
    wp_user: str,
    wp_password: str,
    base_url: str,
    pdf_path: Path | None = None,
) -> int:
    """Deploy documentation to WordPress."""
    print(f"::group::Deployment Configuration")
    print(f"Source directory: {source_dir}")
    print(f"WP_URL length: {len(wp_url)}")
    print(f"WP_URL starts with: {wp_url[:30]}...")
    print(f"WP_URL ends with: ...{wp_url[-30:]}")
    print(f"WP_USER: {wp_user}")
    print(f"WP_PASSWORD length: {len(wp_password)}")
    print(f"Base URL: {base_url}")
    print(f"::endgroup::")

    print(f"\n=== DEBUG: WP_URL = {wp_url}")
    print(f"=== DEBUG: base_url = {base_url}")
    client = WordPressClient(wp_url, wp_user, wp_password)

    # Test the REST API connection first
    print("\n--- Testing REST API connection ---")
    try:
        # Test with pages endpoint (known to work)
        test_result = client._request_json("GET", "pages", params={"per_page": 1})
        print(f"  REST API accessible: got {len(test_result)} pages")
    except Exception as e:
        print(f"  ::error::REST API test failed: {e}")
        print(f"  ::error::This usually means WP_URL is incorrect or the REST API is blocked")
        raise

    html_files = [path for path in source_dir.rglob("*.html") if should_process_file(path, source_dir)]

    print(f"Found {len(html_files)} HTML content files to deploy")

    page_map: dict[str, dict] = {}

    pdf_url = None
    pdf_id = None

    # First pass: upload PDF if provided
    if pdf_path and pdf_path.exists():
        print("\n--- Uploading PDF ---")
        try:
            result = client.upload_media(pdf_path, title="UmbraEdit Manual")
            pdf_id = result["id"]
            pdf_url = result.get("source_url", "")
            print(f"  Uploaded PDF: {pdf_path.name} (ID: {pdf_id}, URL: {pdf_url})")
        except Exception as e:
            print(f"  Warning: Failed to upload PDF: {e}")

    # First pass: upload all images/media
    print("\n--- Uploading media ---")
    media_map: dict[str, int] = {}
    for path in source_dir.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".css", ".js"}:
            rel = path.relative_to(source_dir)
            rel_str = rel.as_posix()
            existing = find_media_by_filename(client, path.name)
            if existing:
                media_map[rel_str] = existing["id"]
                print(f"  Media exists: {rel_str} (ID: {existing['id']})")
            else:
                try:
                    result = client.upload_media(path, title=path.stem)
                    media_map[rel_str] = result["id"]
                    print(f"  Uploaded: {rel_str} (ID: {result['id']})")
                    time.sleep(0.2)
                except Exception as e:
                    print(f"  Warning: Failed to upload {rel_str}: {e}")

    # Second pass: create/update pages in hierarchy order
    def sort_key(path: Path) -> tuple:
        rel = path.relative_to(source_dir)
        slug = get_page_slug(path, source_dir)
        return (MENU_ORDER.get(slug, 9999), len(rel.parts))

    html_files.sort(key=sort_key)

    print("\n--- Creating/Updating pages ---")
    for path in html_files:
        rel = path.relative_to(source_dir)
        slug = get_page_slug(path, source_dir)
        parent_slug = get_parent_slug(path, source_dir)

        html = path.read_text(encoding="utf-8")
        title, content = extract_title_and_content(html)
        content = html_to_wp_content(content, base_url)

        # Prepend PDF download banner if PDF was uploaded
        if pdf_url:
            content = PDF_LINK_TEMPLATE.format(pdf_url=pdf_url, html_url=base_url.rstrip("/")) + "\n\n" + content

        menu_order = MENU_ORDER.get(slug, 9999)

        parent_id = None
        if parent_slug and parent_slug in page_map:
            parent_id = page_map[parent_slug]["id"]
        elif parent_slug:
            parent_page = find_page_by_slug(client, parent_slug)
            if parent_page:
                parent_id = parent_page["id"]
                page_map[parent_slug] = parent_page

        existing = find_page_by_slug(client, slug)

        if existing:
            try:
                result = client.update_page(
                    existing["id"],
                    title=title,
                    content=content,
                    slug=slug,
                    parent=parent_id,
                    menu_order=menu_order,
                )
                page_map[slug] = result
                print(f"  Updated: {slug} (ID: {result['id']})")
            except Exception as e:
                print(f"  Error updating {slug}: {e}")
        else:
            try:
                result = client.create_page(
                    title=title,
                    content=content,
                    slug=slug,
                    parent=parent_id,
                    menu_order=menu_order,
                )
                page_map[slug] = result
                print(f"  Created: {slug} (ID: {result['id']})")
            except Exception as e:
                print(f"  Error creating {slug}: {e}")

        time.sleep(0.3)

    print(f"\n--- Deployment complete: {len(page_map)} pages ---")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Deploy Sphinx HTML docs to WordPress")
    parser.add_argument("--source", required=True, help="Path to the built HTML docs (e.g., dist_doc/html/en)")
    parser.add_argument("--url", help="WordPress REST API base URL (e.g., https://site.com/wp-json/wp/v2)")
    parser.add_argument("--user", help="WordPress username")
    parser.add_argument("--password", help="WordPress application password")
    parser.add_argument("--base-url", help="Base URL of the WordPress site (e.g., https://umbratools.com/edit)")
    parser.add_argument("--pdf", help="Path to PDF manual to upload and link (e.g., umbraedit/assets/manual.pdf)")

    args = parser.parse_args()

    wp_url = args.url or os.environ.get("WP_URL")
    wp_user = args.user or os.environ.get("WP_USER")
    wp_password = args.password or os.environ.get("WP_PASSWORD")
    base_url = (
        args.base_url or os.environ.get("WP_BASE_URL") or (wp_url.replace("/wp-json/wp/v2", "") if wp_url else None)
    )

    if not all([wp_url, wp_user, wp_password, base_url]):
        parser.error(
            "Missing required arguments. Provide --url, --user, --password, "
            "--base-url or set WP_URL, WP_USER, WP_PASSWORD, WP_BASE_URL "
            "environment variables."
        )

    source_dir = Path(args.source).resolve()
    if not source_dir.exists():
        parser.error(f"Source directory does not exist: {source_dir}")

    if not (source_dir / "index.html").exists():
        parser.error(f"Source directory does not contain index.html: {source_dir}")

    pdf_path = Path(args.pdf).resolve() if args.pdf else None

    return deploy_docs(source_dir, wp_url, wp_user, wp_password, base_url, pdf_path)


if __name__ == "__main__":
    sys.exit(main())
