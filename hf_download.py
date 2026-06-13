# /// script
# requires-python = ">=3.9"
# dependencies = ["httpx", "tqdm"]
# ///
"""Simple Hugging Face model downloader.

Usage (installed as `hfd`):
    hfd <url> [<url> ...]
    hfd <url> -o <output_dir>
    hfd <url> --name custom_name.safetensors

Or without installing:
    uv run hf_download.py <url>

Example:
    hfd "https://huggingface.co/MIUProject/VNCCS/resolve/main/models/controlnet/SDXL/AnytestV4.safetensors?download=true"

Set HF_TOKEN in the environment to download from gated/private repos.
"""

import argparse
import os
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

import httpx
from tqdm import tqdm


def filename_from_url(url: str) -> str:
    """Derive a sensible filename from a Hugging Face resolve URL."""
    path = urlsplit(url).path
    return unquote(path.rsplit("/", 1)[-1]) or "download.bin"


def download(url: str, dest: Path, token: str | None) -> None:
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    # Resume support: pick up where a partial .part file left off.
    part = dest.with_suffix(dest.suffix + ".part")
    resume_from = part.stat().st_size if part.exists() else 0
    if resume_from:
        headers["Range"] = f"bytes={resume_from}-"

    with httpx.stream(
        "GET", url, headers=headers, follow_redirects=True, timeout=None
    ) as resp:
        if resume_from and resp.status_code == 200:
            # Server ignored the Range header; start over.
            resume_from = 0
        elif resume_from and resp.status_code != 206:
            resp.raise_for_status()
        else:
            resp.raise_for_status()

        total = int(resp.headers.get("Content-Length", 0)) + resume_from
        mode = "ab" if resume_from else "wb"

        with open(part, mode) as f, tqdm(
            total=total or None,
            initial=resume_from,
            unit="B",
            unit_scale=True,
            unit_divisor=1024,
            desc=dest.name,
        ) as bar:
            for chunk in resp.iter_bytes(chunk_size=1024 * 1024):
                f.write(chunk)
                bar.update(len(chunk))

    part.replace(dest)


def main() -> int:
    parser = argparse.ArgumentParser(prog="hfd", description="Download Hugging Face models.")
    parser.add_argument("urls", nargs="+", help="Hugging Face resolve URL(s).")
    parser.add_argument(
        "-o", "--output-dir", default=".", help="Directory to save into (default: cwd)."
    )
    parser.add_argument(
        "--name", help="Override the output filename (only valid with a single URL)."
    )
    args = parser.parse_args()

    if args.name and len(args.urls) > 1:
        parser.error("--name can only be used with a single URL.")

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    token = os.environ.get("HF_TOKEN")

    for url in args.urls:
        name = args.name or filename_from_url(url)
        dest = out_dir / name
        if dest.exists():
            print(f"✓ {name} already exists, skipping.")
            continue
        print(f"↓ {url}")
        try:
            download(url, dest, token)
        except httpx.HTTPStatusError as e:
            print(f"✗ Failed ({e.response.status_code}): {url}", file=sys.stderr)
            return 1
        print(f"✓ Saved to {dest}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
