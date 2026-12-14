#!/usr/bin/env python3
"""Write a PEP 503 package index for the wheels of all GitHub releases.

The wheels stay where they are, as release assets; the index only links to
them (with their SHA-256), so that

    pip install feldversuch-elmer --extra-index-url https://<owner>.github.io/<repo>/simple/

finds the right wheel for the platform. Release data comes from ``gh``.

Usage: python tools/make_index.py OUTPUT_DIR [--repo OWNER/REPO]
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import subprocess
import urllib.request
from collections import defaultdict
from pathlib import Path

WHEEL = re.compile(r"^(?P<name>[^-]+)-(?P<version>[^-]+)-.*\.whl$")


def normalize(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def gh_json(*args: str):
    return json.loads(subprocess.run(["gh", *args], check=True,
                                     capture_output=True, text=True).stdout)


def sha256_of(asset: dict) -> str:
    digest = asset.get("digest") or ""
    if digest.startswith("sha256:"):
        return digest.split(":", 1)[1]
    h = hashlib.sha256()
    with urllib.request.urlopen(asset["url"]) as response:
        for chunk in iter(lambda: response.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--repo")
    args = parser.parse_args()
    repo = ["--repo", args.repo] if args.repo else []

    releases = gh_json("release", "list", "--limit", "200",
                       "--json", "tagName,isDraft", *repo)
    files = defaultdict(list)
    for release in releases:
        if release["isDraft"]:
            continue
        view = gh_json("release", "view", release["tagName"], "--json", "assets", *repo)
        for asset in view["assets"]:
            m = WHEEL.match(asset["name"])
            if m:
                files[normalize(m["name"])].append((asset["name"], asset["url"], sha256_of(asset)))

    simple = args.output / "simple"
    simple.mkdir(parents=True, exist_ok=True)
    links = []
    for project in sorted(files):
        (simple / project).mkdir(exist_ok=True)
        rows = "\n".join(
            f'    <a href="{html.escape(url)}#sha256={sha}">{html.escape(name)}</a><br>'
            for name, url, sha in sorted(files[project]))
        (simple / project / "index.html").write_text(
            f"<!DOCTYPE html>\n<html><head><meta name=\"pypi:repository-version\" content=\"1.0\">"
            f"<title>Links for {project}</title></head>\n<body>\n<h1>Links for {project}</h1>\n"
            f"{rows}\n</body></html>\n", encoding="utf-8")
        links.append(f'    <a href="{project}/">{project}</a><br>')
    (simple / "index.html").write_text(
        "<!DOCTYPE html>\n<html><head><meta name=\"pypi:repository-version\" content=\"1.0\">"
        "<title>Feldversuch package index</title></head>\n<body>\n"
        + "\n".join(links) + "\n</body></html>\n", encoding="utf-8")
    (args.output / "index.html").write_text(
        "<!DOCTYPE html>\n<html><head><title>Feldversuch</title></head><body>\n"
        "<p>Package index of <a href=\"https://github.com/riehlies/feldversuch\">Feldversuch</a>: "
        "<a href=\"simple/\">simple/</a></p>\n</body></html>\n", encoding="utf-8")
    print(f"index for {len(files)} packages, "
          f"{sum(len(v) for v in files.values())} wheels in {simple}")


if __name__ == "__main__":
    main()
