from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen


SHA = r"[0-9a-f]{40}"
ATTACHMENT = r"https://github\.com/user-attachments/assets/[0-9a-fA-F-]+"
IMAGE = re.compile(rf"!\[([^\]\n]+)\]\(({ATTACHMENT})\)")
START = "<!-- codeviz:start -->"
END = "<!-- codeviz:end -->"


class RenderedImages(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.images: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "img":
            image = dict(attrs)
            alt, src = image.get("alt"), image.get("src")
            if alt and src:
                self.images.append((alt, src))

    def source_for(self, alt: str, attachment: str) -> str:
        attachment_id = attachment.rsplit("/", 1)[1]
        for image_alt, source in self.images:
            if image_alt != alt:
                continue
            if source == attachment:
                return source
            url = urlsplit(source)
            if (
                url.scheme == "https"
                and url.netloc in {"private-user-images.githubusercontent.com", "user-images.githubusercontent.com"}
                and url.path.endswith(f"-{attachment_id}.svg")
            ):
                return source
        raise ValueError(f"GitHub did not render the Codeviz image with alt text {alt!r}.")


def github_api(path: str, *args: str) -> bytes:
    return subprocess.run(
        ["gh", "api", path, *args], check=True, stdout=subprocess.PIPE, timeout=30
    ).stdout


def published_images(body: str, merge_base: str, head: str) -> list[tuple[str, str]]:
    if body.count(START) != 1 or body.count(END) != 1:
        raise ValueError("The published PR must have exactly one Codeviz section.")
    section = body.partition(START)[2].partition(END)
    lines = [line.strip() for line in section[0].splitlines() if line.strip()]
    metadata = f"<!-- base: {merge_base} head: {head} -->"
    if not section[1] or lines[:2] != ["## Codeviz", metadata]:
        raise ValueError("The Codeviz section is malformed or records a stale comparison.")

    images = []
    for line in lines[2:]:
        match = IMAGE.fullmatch(line)
        if not match:
            raise ValueError("The Codeviz section must embed uploaded GitHub images.")
        images.append((match[1], match[2]))
    if not images or len({url for _, url in images}) != len(images):
        raise ValueError("The Codeviz section must contain distinct GitHub image uploads.")
    return images


def verify(repository: str, number: int, merge_base: str, head: str, svgs: list[Path]) -> None:
    pr = json.loads(
        github_api(
            f"repos/{repository}/pulls/{number}", "-H", "Accept: application/vnd.github.full+json"
        )
    )
    if pr["head"]["sha"] != head:
        raise ValueError("The published PR head changed. Regenerate Codeviz for the new comparison.")
    actual_merge_base = github_api(
        f"repos/{repository}/compare/{pr['base']['sha']}...{head}", "--jq", ".merge_base_commit.sha"
    ).decode().strip()
    if actual_merge_base != merge_base:
        raise ValueError("The PR merge base changed. Regenerate Codeviz for the new comparison.")

    images = published_images(pr.get("body") or "", merge_base, head)
    if len(images) != len(svgs):
        raise ValueError(f"Expected {len(svgs)} embedded SVGs, found {len(images)}.")
    rendered = RenderedImages()
    rendered.feed(pr.get("body_html") or "")
    for (alt, url), svg in zip(images, svgs):
        source = rendered.source_for(alt, url)
        local = svg.read_bytes()
        if ET.fromstring(local).tag != "{http://www.w3.org/2000/svg}svg":
            raise ValueError(f"{svg.name} is not an SVG.")
        if source == url:
            uploaded = github_api(url)
        else:
            with urlopen(source, timeout=30) as response:
                uploaded = response.read(len(local) + 1)
        if uploaded != local:
            raise ValueError(f"The uploaded image differs from {svg.name}.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify uploaded Codeviz SVGs on a GitHub PR.")
    parser.add_argument("repository", metavar="OWNER/REPO")
    parser.add_argument("number", type=int)
    parser.add_argument("merge_base")
    parser.add_argument("head")
    parser.add_argument("svgs", nargs="+", type=Path)
    args = parser.parse_args()
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", args.repository) or args.number < 1:
        parser.error("Supply a GitHub OWNER/REPO and a positive PR number.")
    if not all(re.fullmatch(SHA, sha) for sha in (args.merge_base, args.head)):
        parser.error("Use full comparison merge-base and head SHAs.")

    try:
        verify(args.repository, args.number, args.merge_base, args.head, args.svgs)
    except (OSError, subprocess.SubprocessError, ValueError, ET.ParseError, KeyError) as error:
        print(f"Codeviz verification failed: {error}", file=sys.stderr)
        return 1

    print(f"Verified {len(args.svgs)} Codeviz SVG attachment(s) on {args.repository}#{args.number}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
