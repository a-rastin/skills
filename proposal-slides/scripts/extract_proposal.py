#!/usr/bin/env python3
"""Extract text (and logo candidates) from a Persian research-proposal PDF or DOCX.

Usage: extract_proposal.py INPUT.(pdf|docx) OUTDIR

Writes OUTDIR/proposal.txt  (reading-order text, tables flattened with " | ")
       OUTDIR/images/*      (embedded images, biggest-first naming, for logo pick)
and prints a short summary. The text is what Claude reads to fill content.json,
and what validate_content.py compares verbatim fields against.
"""
import subprocess, sys, zipfile, shutil
from pathlib import Path


def pdf(src: Path, out: Path):
    txt = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(src), "-"],
                         capture_output=True, text=True).stdout
    (out / "proposal.txt").write_text(txt, encoding="utf-8")
    img = out / "images"; img.mkdir(exist_ok=True)
    # -png keeps transparency-friendly output; -all keeps native jpg when possible
    subprocess.run(["pdfimages", "-png", "-f", "1", "-l", "3", str(src), str(img / "p")],
                   capture_output=True)
    return txt


def docx(src: Path, out: Path):
    import docx as D
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    d = D.Document(str(src))
    lines = []
    for el in d.element.body.iterchildren():
        tag = el.tag.split('}')[1]
        if tag == "p":
            p = Paragraph(el, d)
            t = p.text.strip()
            if t:
                style = (p.style.name or "") if p.style is not None else ""
                lines.append(("# " if style.lower().startswith("heading") else "") + t)
        elif tag == "tbl":
            for row in Table(el, d).rows:
                cells, seen = [], set()
                for c in row.cells:
                    if id(c._tc) in seen:
                        continue
                    seen.add(id(c._tc)); cells.append(c.text.strip().replace("\n", " "))
                lines.append(" | ".join(cells))
            lines.append("")
    txt = "\n".join(lines)
    (out / "proposal.txt").write_text(txt, encoding="utf-8")
    img = out / "images"; img.mkdir(exist_ok=True)
    with zipfile.ZipFile(src) as z:
        for n in z.namelist():
            if n.startswith("word/media/"):
                (img / Path(n).name).write_bytes(z.read(n))
    return txt


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    ext = src.suffix.lower()
    txt = pdf(src, out) if ext == ".pdf" else docx(src, out) if ext == ".docx" else sys.exit("need .pdf or .docx")
    imgs = sorted((out / "images").glob("*"), key=lambda p: -p.stat().st_size)
    # drop tiny decorations (<2KB)
    for p in imgs:
        if p.stat().st_size < 2048:
            p.unlink()
    imgs = [p for p in imgs if p.exists()]
    print(f"text chars: {len(txt)}  ({out/'proposal.txt'})")
    if len(txt.strip()) < 200:
        print("WARNING: almost no text -> probably a scanned PDF; OCR is needed (tell the user if you cannot).")
    print("logo candidates (view them with Read, pick the university emblem):")
    for p in imgs[:8]:
        print("  ", p, p.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
