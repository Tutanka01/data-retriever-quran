#!/usr/bin/env python3
"""Quran recitations retriever.

Usage:
  python quran_retriever.py https://download.quranicaudio.com/quran/badr_al_turki/opus/012.opus
  python quran_retriever.py https://download.quranicaudio.com/quran/badr_al_turki/opus/012.opus --download
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from dataclasses import dataclass
from typing import Iterable, Tuple
from urllib.parse import urlparse
from urllib.request import Request, urlopen


TOTAL_SURAH = 114
DEFAULT_EXTENSION = "opus"


@dataclass(frozen=True)
class ParsedSource:
    base_url: str
    reciter: str
    extension: str


def parse_source_url(url: str) -> ParsedSource:
    parsed = urlparse(url)
    if not parsed.scheme or not parsed.netloc:
        raise ValueError("Invalid URL: missing scheme or host")

    path = parsed.path.rstrip("/")
    parts = path.split("/")
    if len(parts) < 3:
        raise ValueError("Invalid URL: expected /quran/<reciter>/.../<file>")

    filename = parts[-1]
    if "." not in filename:
        raise ValueError("Invalid URL: expected a filename with extension")

    extension = filename.split(".")[-1].lower() or DEFAULT_EXTENSION
    reciter = parts[-3]
    base_path = "/".join(parts[:-1])
    base_url = f"{parsed.scheme}://{parsed.netloc}{base_path}"
    return ParsedSource(base_url=base_url, reciter=reciter, extension=extension)


def build_surah_urls(source: ParsedSource) -> Iterable[Tuple[int, str]]:
    for surah in range(1, TOTAL_SURAH + 1):
        number = str(surah).zfill(3)
        yield surah, f"{source.base_url}/{number}.{source.extension}"


def url_exists(url: str, timeout: int = 20) -> bool:
    request = Request(url, method="HEAD")
    try:
        with urlopen(request, timeout=timeout) as response:
            return response.status == 200
    except Exception:
        return False


def download_file(url: str, dest_path: str, timeout: int = 60) -> None:
    request = Request(url, method="GET")
    with urlopen(request, timeout=timeout) as response:
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        with open(dest_path, "wb") as f:
            while True:
                chunk = response.read(1024 * 256)
                if not chunk:
                    break
                f.write(chunk)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Retrieve Quran recitations from a reciter URL."
    )
    parser.add_argument("url", help="Example: https://.../badr_al_turki/opus/012.opus")
    parser.add_argument(
        "--download",
        action="store_true",
        help="Download all available surah instead of dry-run",
    )
    parser.add_argument(
        "--sleep",
        type=float,
        default=0.0,
        help="Delay (seconds) between requests",
    )
    parser.add_argument(
        "--output",
        default="data-retriever",
        help="Base output folder",
    )
    args = parser.parse_args()

    try:
        source = parse_source_url(args.url)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    output_dir = os.path.join(args.output, source.reciter)
    print(f"Reciter: {source.reciter}")
    print(f"Base URL: {source.base_url}")
    print(f"Extension: {source.extension}")
    print(f"Mode: {'download' if args.download else 'dry-run'}")
    print(f"Output: {output_dir}")

    available = 0
    missing = 0

    for surah, surah_url in build_surah_urls(source):
        exists = url_exists(surah_url)
        status = "OK" if exists else "MISSING"
        print(f"{str(surah).zfill(3)} {status} {surah_url}")
        if exists:
            available += 1
            if args.download:
                filename = os.path.basename(surah_url)
                dest = os.path.join(output_dir, filename)
                download_file(surah_url, dest)
        else:
            missing += 1

        if args.sleep > 0:
            time.sleep(args.sleep)

    print(f"Done. Available: {available}, Missing: {missing}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
