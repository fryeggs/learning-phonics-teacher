#!/usr/bin/env python3
"""Download reviewed human phonics recordings and write an audit manifest."""

import hashlib
import json
from pathlib import Path
import ssl
import sys
from urllib.request import Request, urlopen

import certifi

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app.data.phonics_audio import CREDIT, HUMAN_AUDIO_BY_PHONEME  # noqa: E402


def sync(output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = {}
    tls_context = ssl.create_default_context(cafile=certifi.where())
    for phoneme, metadata in HUMAN_AUDIO_BY_PHONEME.items():
        target = output_dir / metadata.filename
        request = Request(metadata.source_url, headers={"User-Agent": "Learning-Phonics/1.0"})
        with urlopen(request, timeout=30, context=tls_context) as response:
            data = response.read()
        if len(data) <= 1000 or not (data.startswith(b"ID3") or data.startswith(b"\xff")):
            raise RuntimeError(f"Invalid MP3 response for {phoneme}: {metadata.source_url}")
        target.write_bytes(data)
        manifest[phoneme] = {
            "file": metadata.filename,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "source_url": metadata.source_url,
            "source_page": metadata.source_page,
            "credit": CREDIT,
        }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    sync(ROOT / "frontend" / "public" / "audio" / "phonics" / "human")
