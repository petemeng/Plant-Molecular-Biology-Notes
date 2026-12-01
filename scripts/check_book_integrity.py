"""Audit Markdown & SVG quality gates across Plant-Molecular-Biology-Notes.

Checks:
1. Every page in mkdocs.yml exists and meets structural expectations.
2. No full-width exclamation marks (！) or prohibited colloquialisms.
3. No unrendered LaTeX $...$ math delimiters outside code spans/fences.
4. No accidental multi-word ~...~ tilde pairing that corrupts subscripts.
5. All local Markdown and image links resolve to existing files.
6. All SVG assets are valid XML documents.
"""
from __future__ import annotations
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET
import yaml

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

FORBIDDEN_TERMS = [
    "大坑", "翻车", "顶刊", "神仙", "小老头", "夫妻店", "集团军",
    "手把手", "四把金钥匙", "神菌", "进阶深挖", "上路前先校准路牌",
    "导师带你看原图", "组会精读",
]


def nav_entries(items):
    for item in items:
        for title, value in item.items():
            if isinstance(value, list):
                yield from nav_entries(value)
            else:
                yield title, value


def strip_code(md_text: str) -> str:
    # Remove fenced code blocks
    no_fences = re.sub(r"```[\s\S]*?```", "", md_text)
    # Replace inline code spans with placeholder so adjacent ~ or ^ never fuse
    return re.sub(r"`[^`\n]+`", " CODE ", no_fences)


def main() -> int:
    raw_cfg = (ROOT / "mkdocs.yml").read_text(encoding="utf-8-sig")
    clean_cfg = re.sub(r"!!python/[^\n]+", '""', raw_cfg)
    config = yaml.load(clean_cfg, Loader=yaml.BaseLoader)
    pages = list(nav_entries(config["nav"]))

    errors: list[str] = []
    warnings: list[str] = []

    # 1. Validate SVG XML syntax
    svg_dir = DOCS / "assets/images/textbook"
    svg_files = sorted(svg_dir.glob("*.svg")) if svg_dir.exists() else []
    for svg in svg_files:
        try:
            ET.parse(svg)
        except ET.ParseError as exc:
            errors.append(f"[Invalid SVG XML] {svg.relative_to(ROOT)}: {exc}")

    # 2. Validate every page in mkdocs.yml
    for title, rel_source in pages:
        md_path = DOCS / rel_source
        if not md_path.exists():
            errors.append(f"[Missing Page] {rel_source} ({title})")
            continue

        raw = md_path.read_text(encoding="utf-8")
        cleaned = strip_code(raw)

        # Full-width exclamation check
        if "！" in cleaned:
            for idx, line in enumerate(raw.splitlines(), 1):
                if "！" in strip_code(line):
                    errors.append(f"[Exclamation Mark '！'] {rel_source}:{idx} -> {line.strip()[:80]}")

        # Forbidden colloquial terms
        for term in FORBIDDEN_TERMS:
            if term in cleaned:
                errors.append(f"[Forbidden Term '{term}'] {rel_source}")

        # Raw $...$ LaTeX check (exclude escaped \$)
        for idx, line in enumerate(cleaned.splitlines(), 1):
            unescaped = re.sub(r"\\\$", "", line)
            if re.search(r"\$[^\$\n]+\$", unescaped) or "$$" in unescaped:
                errors.append(f"[Raw LaTeX '$' Delimiter] {rel_source}:{idx} -> {line.strip()[:80]}")

            # Accidental long ~...~ subscript check (pymdownx.tilde turns ~text~ into <sub>text</sub>)
            # Legitimate subscripts like ~D~, ~max~, ~total~, ~1/2~, ~q,target~ are short (<18 chars, no spaces)
            no_strike = re.sub(r"~~[^~]+~~", "", unescaped)
            for m in re.finditer(r"(?<!~)~([^~\n]+)~(?!~)", no_strike):
                sub_body = m.group(1)
                if len(sub_body) > 20 or " " in sub_body.strip():
                    errors.append(
                        f"[Accidental Subscript '~...~'] {rel_source}:{idx} -> ~{sub_body[:40]}~"
                    )

        # Link and image resolution check (ignore escaped \[...\])
        for m in re.finditer(r"(?<!\\)!?\[[^\]\\]*\]\(([^)]+)\)", cleaned):
            raw_target = m.group(1).strip()
            # Strip optional title or attr
            href = raw_target.split()[0].strip("<>")
            parsed = urlsplit(href)
            if parsed.scheme in ("http", "https", "mailto"):
                if m.group(0).startswith("!["):
                    errors.append(f"[Remote Image Forbidden] {rel_source} -> {href}")
                continue
            if not parsed.path:
                continue
            target_file = (md_path.parent / unquote(parsed.path)).resolve()
            if not target_file.exists():
                errors.append(f"[Broken Local Link/Image] {rel_source} -> {href}")

        # Chapter-specific structural checks
        is_chapter = bool(re.match(r"ch\d{2}-", md_path.name))
        if is_chapter:
            if "!!! abstract" not in raw:
                errors.append(f"[Missing '!!! abstract'] {rel_source}")
            q_count = len(re.findall(r"^\?\?\?\s+question\s+", raw, flags=re.MULTILINE))
            if q_count < 5:
                errors.append(f"[Insufficient Self-Test Questions ({q_count} < 5)] {rel_source}")
            if not re.search(r"!\[[^\]]*\]\([^)]+\.(?:png|jpg|jpeg|webp)\)", raw, flags=re.IGNORECASE):
                errors.append(f"[Missing Figure] {rel_source}")
            if "|" not in cleaned:
                errors.append(f"[Missing Markdown Table] {rel_source}")
            if not re.search(r"^##\s+.*参考文献", raw, flags=re.MULTILINE):
                errors.append(f"[Missing References Section] {rel_source}")
            han_count = len(re.findall(r"[\u4e00-\u9fff]", cleaned))
            if han_count < 4500:
                warnings.append(f"[Short Chapter ({han_count} Han chars)] {rel_source}")

    if warnings:
        print("Warnings:")
        for w in warnings:
            print("  WARN:", w)

    if errors:
        print(f"Integrity audit FAILED with {len(errors)} error(s):", file=sys.stderr)
        for err in errors[:60]:
            print("  ERR:", err, file=sys.stderr)
        return 1

    print(
        f"Integrity audit PASSED: {len(pages)} nav pages, {len(svg_files)} valid SVG figures, "
        f"{len(warnings)} warning(s), 0 errors."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
