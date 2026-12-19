#!/usr/bin/env python3
"""UmbraEdit - Simple WordPress page updater for GitHub Actions."""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request

# Copyright (C) 2026 B.D. Murphy and UmbraEdit contributors.


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    parser.add_argument("--url", required=True)
    parser.add_argument("--user", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--pdf", default=None)
    args = parser.parse_args()

    auth = base64.b64encode(f"{args.user}:{args.password}".encode()).decode()

    # Find the main HTML file
    html_file = None
    for name in ("index.html", "index.htm"):
        p = os.path.join(args.source, name)
        if os.path.exists(p):
            html_file = p
            break
    if not html_file:
        print(f"::error::No index.html found in {args.source}")
        sys.exit(1)

    with open(html_file, "r", encoding="utf-8") as f:
        content = f.read()

    data = json.dumps({
        "content": content,
        "status": "publish",
    }).encode()

    req = urllib.request.Request(
        args.url,
        data=data,
        headers={
            "Authorization": f"Basic {auth}",
            "Content-Type": "application/json",
        },
        method="PATCH",
    )

    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read().decode())
            print(f"::notice::Updated page {result.get('id')}: {result.get('link')}")
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        print(f"::error::WordPress API error {e.code}: {body}")
        sys.exit(1)


if __name__ == "__main__":
    main()
