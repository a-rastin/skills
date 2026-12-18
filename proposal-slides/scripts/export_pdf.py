#!/usr/bin/env python3
"""Export the HTML deck to a 16:9 PDF (one page per slide) and check every slide for overflow.

Usage: export_pdf.py deck.html deck.pdf [--theme light|dark] [--shots DIR]
--shots DIR also saves a PNG per slide so Claude can look at them (always do this before delivering).
Playwright + Chromium are preinstalled in the workspace; otherwise: pip install playwright && playwright install chromium
"""
import argparse, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("html"); ap.add_argument("pdf")
ap.add_argument("--theme", choices=["light", "dark"], default="light")
ap.add_argument("--shots")
a = ap.parse_args()

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
    pg.goto(Path(a.html).resolve().as_uri())
    pg.evaluate("t=>{document.documentElement.setAttribute('data-theme',t);document.documentElement.setAttribute('data-forced','1')}", a.theme)
    pg.evaluate("document.fonts.ready")
    n = pg.evaluate("window.__deck.count()")
    bad = []
    if a.shots: Path(a.shots).mkdir(parents=True, exist_ok=True)
    for i in range(n):
        pg.evaluate(f"window.__deck.show({i})")
        info = pg.evaluate("""()=>{const s=document.querySelector('.slide.active');return {fit:s.dataset.fit||'1',of:s.dataset.overflow||'0'}}""")
        if info["of"] == "1" or float(info["fit"]) < 0.62:
            bad.append((i + 1, info["fit"], info["of"]))
        if a.shots: pg.screenshot(path=str(Path(a.shots) / f"slide-{i+1:02d}.png"))
    # the print stylesheet lays every slide out as its own page; re-run autofit with all of them visible
    pg.emulate_media(media="print")
    pg.evaluate("window.__deck.all().forEach(s=>window.__deck.fit(s))")
    pg.pdf(path=a.pdf, width="1280px", height="720px", print_background=True, margin=dict(top="0", bottom="0", left="0", right="0"))
    b.close()
print(f"{n} slides -> {a.pdf}")
for i, fit, of in bad:
    print(f"SLIDE {i}: text had to shrink to {float(fit):.0%}{' and STILL overflows' if of=='1' else ''} -> shorten the content or split the slide")
sys.exit(1 if any(of == "1" for _, _, of in bad) else 0)
