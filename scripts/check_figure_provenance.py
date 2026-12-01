"""Verify all registered CC BY paper figures, Wikimedia Commons open figures,
and CNS-grade textbook illustrations across Plant-Molecular-Biology-Notes.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
PAPERS_DIR = DOCS / "assets/images/papers"
COMMONS_DIR = DOCS / "assets/images/commons"
TEXTBOOK_DIR = DOCS / "assets/images/textbook"
IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def main() -> None:
    # 1. Ensure hand-coded SVGs are retired from textbook/
    leftover_svgs = list(TEXTBOOK_DIR.glob("*.svg")) if TEXTBOOK_DIR.exists() else []
    assert not leftover_svgs, f"Hand-coded SVGs must be retired from textbook/: {leftover_svgs}"

    # 2. Verify CC BY Published Paper Figures
    p_manifest = PAPERS_DIR / "papers-sources.json"
    assert p_manifest.is_file(), "Missing papers-sources.json"
    p_records = json.loads(p_manifest.read_text(encoding="utf-8"))["figures"]
    p_seen = set()
    for r in p_records:
        for k in ("file", "article_title", "authors", "year", "doi", "article_url", "figure", "source_url", "license", "license_url", "license_evidence_url", "sha256", "chapter"):
            assert r.get(k), f"Incomplete paper record ({k}): {r.get('file')}"
        assert "NC" not in r["license"].upper() and "ND" not in r["license"].upper(), f"Restricted license: {r}"
        f = PAPERS_DIR / r["file"]
        assert f.is_file(), f"Missing paper image: {f}"
        assert f.name not in p_seen, f"Duplicate paper entry: {f.name}"
        p_seen.add(f.name)
        assert hashlib.sha256(f.read_bytes()).hexdigest() == r["sha256"], f"SHA256 mismatch: {f.name}"
        for url_field in ("article_url", "source_url", "license_url", "license_evidence_url"):
            assert urlparse(r[url_field]).scheme in ("http", "https"), f"Invalid URL in {f.name}: {r[url_field]}"
        ch_path = DOCS / r["chapter"]
        assert ch_path.is_file(), f"Missing chapter {r['chapter']} for {f.name}"
        ch_text = ch_path.read_text(encoding="utf-8")
        assert f"assets/images/papers/{f.name}" in ch_text, f"Paper figure {f.name} not embedded in {r['chapter']}"
        assert r["doi"].lower() in ch_text.lower(), f"DOI {r['doi']} missing in {r['chapter']} for {f.name}"

    p_disk = {p.name for p in PAPERS_DIR.iterdir() if p.is_file() and p.suffix.lower() in IMG_EXTS}
    assert p_seen == p_disk, f"Unregistered or missing files in papers/: {p_seen ^ p_disk}"

    # 3. Verify Wikimedia Commons Figures
    c_manifest = COMMONS_DIR / "commons-sources.json"
    assert c_manifest.is_file(), "Missing commons-sources.json"
    c_records = json.loads(c_manifest.read_text(encoding="utf-8"))["figures"]
    c_seen = set()
    for r in c_records:
        for k in ("file", "wiki_title", "artist", "commons_page_url", "source_url", "license", "sha256", "chapter"):
            assert r.get(k), f"Incomplete commons record ({k}): {r.get('file')}"
        assert "NC" not in r["license"].upper() and "ND" not in r["license"].upper(), f"Restricted commons license: {r}"
        f = COMMONS_DIR / r["file"]
        assert f.is_file(), f"Missing commons image: {f}"
        assert f.name not in c_seen, f"Duplicate commons entry: {f.name}"
        c_seen.add(f.name)
        assert hashlib.sha256(f.read_bytes()).hexdigest() == r["sha256"], f"SHA256 mismatch: {f.name}"
        ch_path = DOCS / r["chapter"]
        assert ch_path.is_file(), f"Missing chapter {r['chapter']} for {f.name}"
        ch_text = ch_path.read_text(encoding="utf-8")
        assert f"assets/images/commons/{f.name}" in ch_text, f"Commons figure {f.name} not embedded in {r['chapter']}"

    c_disk = {p.name for p in COMMONS_DIR.iterdir() if p.is_file() and p.suffix.lower() in IMG_EXTS}
    assert c_seen == c_disk, f"Unregistered or missing files in commons/: {c_seen ^ c_disk}"

    # 4. Verify all Nano-Banana textbook illustrations on disk are used in docs
    t_disk = {p.name for p in TEXTBOOK_DIR.iterdir() if p.is_file() and p.suffix.lower() in IMG_EXTS}
    all_md = "\n".join(md.read_text(encoding="utf-8") for md in DOCS.rglob("*.md"))
    for t_img in sorted(t_disk):
        assert f"assets/images/textbook/{t_img}" in all_md, f"Unused textbook illustration: {t_img}"

    print(
        f"Verified {len(p_records)} CC BY paper figures + {len(c_records)} Wikimedia Commons figures + "
        f"{len(t_disk)} CNS textbook illustrations = {len(p_records) + len(c_records) + len(t_disk)} total figures!"
    )


if __name__ == "__main__":
    main()
