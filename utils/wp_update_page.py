#!/usr/bin/env python3
"""UmbraEdit - Extract page content from built HTML for WordPress update.

This file is a part of UmbraEdit.

Copyright (C) 2026 B.D. Murphy and UmbraEdit contributors.

Reads a built Sphinx HTML page, extracts the body content (stripping
scripts, styles, and Sphinx chrome), and writes a JSON payload suitable
for the WordPress REST API pages endpoint.

Usage:
    python3 utils/wp_update_page.py <input.html> <output.json>
"""

from __future__ import annotations

import json
import re
import sys

from pathlib import Path


def extract_body(html: str) -> str:
    """Extract the main body content from a Sphinx HTML page."""
    body_match = re.search(r"<body[^>]*>(.*?)</body>", html, re.DOTALL)
    if not body_match:
        return ""
    body = body_match.group(1)
    # Remove script and style blocks
    body = re.sub(r"<script[^>]*>.*?</script>", "", body, flags=re.DOTALL)
    body = re.sub(r"<style[^>]*>.*?</style>", "", body, flags=re.DOTALL)
    # Remove Sphinx navigation and sidebar elements
    body = re.sub(r'<div class="wp-block-template-part".*?</div>\s*</div>', "", body, flags=re.DOTALL)
    body = re.sub(r"<aside[^>]*>.*?</aside>", "", body, flags=re.DOTALL)
    body = re.sub(r"<footer[^>]*>.*?</footer>", "", body, flags=re.DOTALL)
    body = re.sub(r"<header[^>]*>.*?</header>", "", body, flags=re.DOTALL)
    return body.strip()


def main() -> int:
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <input.html> <output.json>")
        return 1

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])

    if not input_path.is_file():
        print(f"::error::Input file not found: {input_path}")
        return 1

    html = input_path.read_text(encoding="utf-8")
    body = extract_body(html)

    if not body:
        print("::error::No body content found in the HTML file")
        return 1

    payload = {"content": body}
    output_path.write_text(json.dumps(payload), encoding="utf-8")
    print(f"Wrote {len(body)} chars of content to {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
