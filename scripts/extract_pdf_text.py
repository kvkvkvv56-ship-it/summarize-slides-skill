#!/usr/bin/env python3
"""Extract page-aware text from a PDF into Markdown and JSON.

The script intentionally uses optional backends so the skill can run in many
agent environments without requiring one specific PDF skill.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Callable, Iterable


def normalize_page_text(text: str | None) -> str:
    if not text:
        return ""
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    return "\n".join(lines).strip()


def split_pdftotext_pages(text: str) -> list[str]:
    pages = text.split("\f")
    if pages and not pages[-1].strip():
        pages = pages[:-1]
    return [normalize_page_text(page) for page in pages]


def extract_with_pdftotext(pdf_path: Path) -> tuple[str, list[str]]:
    if not shutil.which("pdftotext"):
        raise RuntimeError("pdftotext not found")
    result = subprocess.run(
        ["pdftotext", "-layout", "-enc", "UTF-8", str(pdf_path), "-"],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "pdftotext failed")
    pages = split_pdftotext_pages(result.stdout)
    if not any(page.strip() for page in pages):
        raise RuntimeError("pdftotext returned no readable text")
    return "pdftotext", pages


def extract_with_pypdf(pdf_path: Path) -> tuple[str, list[str]]:
    try:
        from pypdf import PdfReader  # type: ignore
    except Exception as exc:  # pragma: no cover - optional dependency
        raise RuntimeError(f"pypdf unavailable: {exc}") from exc

    reader = PdfReader(str(pdf_path))
    pages = [normalize_page_text(page.extract_text()) for page in reader.pages]
    if not any(page.strip() for page in pages):
        raise RuntimeError("pypdf returned no readable text")
    return "pypdf", pages


def extract_with_pypdf2(pdf_path: Path) -> tuple[str, list[str]]:
    try:
        from PyPDF2 import PdfReader  # type: ignore
    except Exception as exc:  # pragma: no cover - optional dependency
        raise RuntimeError(f"PyPDF2 unavailable: {exc}") from exc

    reader = PdfReader(str(pdf_path))
    pages = [normalize_page_text(page.extract_text()) for page in reader.pages]
    if not any(page.strip() for page in pages):
        raise RuntimeError("PyPDF2 returned no readable text")
    return "PyPDF2", pages


def extract_with_pdfplumber(pdf_path: Path) -> tuple[str, list[str]]:
    try:
        import pdfplumber  # type: ignore
    except Exception as exc:  # pragma: no cover - optional dependency
        raise RuntimeError(f"pdfplumber unavailable: {exc}") from exc

    with pdfplumber.open(str(pdf_path)) as pdf:
        pages = [normalize_page_text(page.extract_text()) for page in pdf.pages]
    if not any(page.strip() for page in pages):
        raise RuntimeError("pdfplumber returned no readable text")
    return "pdfplumber", pages


def iter_backends(prefer: str | None) -> Iterable[Callable[[Path], tuple[str, list[str]]]]:
    backends: list[tuple[str, Callable[[Path], tuple[str, list[str]]]]] = [
        ("pdftotext", extract_with_pdftotext),
        ("pypdf", extract_with_pypdf),
        ("PyPDF2", extract_with_pypdf2),
        ("pdfplumber", extract_with_pdfplumber),
    ]
    if prefer:
        selected = [item for item in backends if item[0].lower() == prefer.lower()]
        if not selected:
            raise SystemExit(f"Unknown backend: {prefer}")
        return [selected[0][1]]
    return [backend for _, backend in backends]


def write_markdown(pdf_path: Path, pages: list[str], method: str, md_path: Path) -> None:
    title = pdf_path.stem
    lines = [
        f"# Extracted text: {title}",
        "",
        f"- Source: `{pdf_path}`",
        f"- Extraction method: `{method}`",
        f"- Page count: {len(pages)}",
        "",
    ]
    for index, text in enumerate(pages, start=1):
        lines.extend([f"## Page {index}", "", text or "[No text extracted]", ""])
    md_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract page-aware PDF text into Markdown and JSON.")
    parser.add_argument("pdf", nargs="?", help="Path to the source PDF")
    parser.add_argument("--out-dir", help="Directory for extracted Markdown and JSON")
    parser.add_argument("--stem", help="Output stem. Defaults to the PDF stem.")
    parser.add_argument("--backend", help="Force one backend: pdftotext, pypdf, PyPDF2, or pdfplumber")
    args = parser.parse_args()

    if not args.pdf:
        parser.print_help()
        return 0

    pdf_path = Path(args.pdf).expanduser().resolve()
    if not pdf_path.exists():
        print(f"PDF not found: {pdf_path}", file=sys.stderr)
        return 2
    if pdf_path.suffix.lower() != ".pdf":
        print(f"Expected a .pdf file: {pdf_path}", file=sys.stderr)
        return 2

    out_dir = Path(args.out_dir).expanduser().resolve() if args.out_dir else pdf_path.parent / f"Summary - {pdf_path.stem}"
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = args.stem or pdf_path.stem

    failures: list[str] = []
    method = ""
    pages: list[str] = []
    for backend in iter_backends(args.backend):
        try:
            method, pages = backend(pdf_path)
            break
        except Exception as exc:  # pragma: no cover - backend availability varies
            failures.append(str(exc))

    if not pages:
        print("No PDF extraction backend succeeded.", file=sys.stderr)
        for failure in failures:
            print(f"- {failure}", file=sys.stderr)
        return 3

    md_path = out_dir / f"{stem}_extracted.md"
    json_path = out_dir / f"{stem}_extracted.json"
    write_markdown(pdf_path, pages, method, md_path)
    payload = {
        "source": str(pdf_path),
        "method": method,
        "page_count": len(pages),
        "pages": [{"page": index, "text": text} for index, text in enumerate(pages, start=1)],
        "warnings": failures,
        "markdown_path": str(md_path),
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps({"ok": True, "method": method, "pages": len(pages), "markdown": str(md_path), "json": str(json_path)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
