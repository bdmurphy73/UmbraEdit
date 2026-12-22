#!/usr/bin/env python3
"""UmbraEdit - Remove the legacy WordPress-page documentation deployment.

This file is a part of UmbraEdit.

Copyright (C) 2026 B.D. Murphy and UmbraEdit contributors.

The documentation was first deployed as ordinary WordPress *pages* under the
"Docs" page (/edit/docs). The UmbraEdit Docs plugin now serves the docs from
a dedicated `docs` custom post type at the same URL, so the legacy pages are
obsolete. This script moves them (and optionally the parent "Docs" page) to
the trash — nothing is hard-deleted, so the content is recoverable from
wp-admin > Trash.

Usage:
    .venv/bin/python utils/wp_cleanup_legacy_docs.py \
        --url https://umbratools.com/wp-json/wp/v2 \
        --user "$WP_USER" \
        --password "$WP_APP_PASSWORD" \
        --parent-id 3979394 \
        [--include-parent] [--dry-run]
"""

from __future__ import annotations

import argparse
import sys
import time

import requests


def main() -> int:
    parser = argparse.ArgumentParser(description="Trash the legacy /edit/docs page deployment")
    parser.add_argument("--url", required=True, help="WordPress REST API base URL")
    parser.add_argument("--user", required=True, help="WordPress username")
    parser.add_argument("--password", required=True, help="WordPress application password")
    parser.add_argument("--parent-id", type=int, required=True, help="ID of the legacy 'Docs' parent page")
    parser.add_argument("--include-parent", action="store_true", help="Also trash the parent page itself")
    parser.add_argument("--dry-run", action="store_true", help="List what would be trashed without calling DELETE")
    args = parser.parse_args()

    base = args.url.rstrip("/")
    session = requests.Session()
    session.auth = (args.user, args.password)
    session.headers.update({"User-Agent": "UmbraEdit-Docs-Cleanup/1.0"})

    # Collect every published page under the legacy parent (paginated).
    targets: list[dict] = []
    page = 1
    while True:
        resp = session.get(
            f"{base}/pages",
            params={"parent": args.parent_id, "per_page": 100, "page": page, "status": "publish"},
            timeout=60,
        )
        resp.raise_for_status()
        batch = resp.json()
        if not isinstance(batch, list) or not batch:
            break
        targets.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    if args.include_parent:
        resp = session.get(f"{base}/pages/{args.parent_id}", timeout=60)
        resp.raise_for_status()
        parent = resp.json()
        print(f"Parent page: {parent.get('title', {}).get('rendered')!r} (id {args.parent_id}) -> will be trashed")

    print(f"Legacy child pages found: {len(targets)}")
    if args.dry_run:
        for item in targets:
            print(f"  would trash: {item.get('slug')} (id {item['id']})")
        return 0

    trashed = 0
    failed = 0
    for item in targets:
        try:
            resp = session.delete(f"{base}/pages/{item['id']}", timeout=60)  # Trash, not force-delete.
            if resp.status_code >= 400:
                failed += 1
                print(f"  ::error::trash {item.get('slug')} (id {item['id']}): HTTP {resp.status_code}")
            else:
                trashed += 1
            time.sleep(0.2)
        except requests.RequestException as exc:
            failed += 1
            print(f"  ::error::trash {item.get('slug')} (id {item['id']}): {exc}")

    if args.include_parent:
        try:
            resp = session.delete(f"{base}/pages/{args.parent_id}", timeout=60)
            if resp.status_code >= 400:
                failed += 1
                print(f"  ::error::trash parent (id {args.parent_id}): HTTP {resp.status_code}")
            else:
                trashed += 1
                print(f"  trashed: parent page (id {args.parent_id})")
        except requests.RequestException as exc:
            failed += 1
            print(f"  ::error::trash parent (id {args.parent_id}): {exc}")

    print(f"\nDone: {trashed} trashed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
