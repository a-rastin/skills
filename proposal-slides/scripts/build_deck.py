#!/usr/bin/env python3
"""Render content.json -> ONE self-contained Persian RTL HTML deck (fonts, logo, CSS, JS embedded).

Usage: build_deck.py content.json --out deck.html [--fonts-dir DIR] [--theme light|dark] [--report report.json]

The script owns everything that must be identical across decks: fixed slide titles, banner + sidebar,
Persian digits (except inside $math$), font embedding, light/dark themes, graphics.
Claude owns the *content* (see references/content-schema.md).  Exit code 2 = content errors to fix.
"""
import argparse, base64, html, json, math, re, sys
from pathlib import Path

SK = Path(__file__).resolve().parent.parent
A = SK / "assets"

# ----------------------------------------------------------------------------- text helpers
FA = "۰۱۲۳۴۵۶۷۸۹"
def fad(s):
    s = str(s)
    s = s.translate({ord(c): FA[i] for i, c in enumerate("٠١٢٣٤٥٦٧٨٩")})
    return re.sub(r"[0-9]", lambda m: FA[int(m.group())], s)

LATIN = re.compile(r"[A-Za-z][A-Za-z0-9.'’\-]*(?:[ \u00a0]+[A-Za-z][A-Za-z0-9.'’\-]*)*")
def rich(t):
    """Escape + Persian digits + English runs in Times + $math$ kept LTR with Latin digits + **bold**."""
    if t is None:
        return ""
    t = str(t)
    store = []
    def keep(h):
        store.append(h); return f"\x00{len(store)-1}\x00"
    t = re.sub(r"\$(.+?)\$", lambda m: keep(f'<span class="math">{html.escape(m.group(1), quote=False)}</span>'), t)
    t = LATIN.sub(lambda m: keep(f'<span class="en">{fad(html.escape(m.group(), quote=False))}</span>'), t)
    t = html.escape(t, quote=False)
    t = fad(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = t.replace("\n", "<br>")
    return re.sub(r"\x00(\d+)\x00", lambda m: store[int(m.group(1))], t)

# ----------------------------------------------------------------------------- icons (24x24 stroke)
ICONS = {
 "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.2"/>',
 "check": '<path d="M20 6 9 17l-5-5"/>', "x": '<path d="M18 6 6 18M6 6l12 12"/>',
 "flask": '<path d="M9 3h6M10 3v6L4.6 19a2 2 0 0 0 1.8 3h11.2a2 2 0 0 0 1.8-3L14 9V3"/><path d="M7.5 15h9"/>',
 "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21v-1a6 6 0 0 1 6-6h4a6 6 0 0 1 6 6v1"/>',
 "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2 21v-1a6 6 0 0 1 6-6h2a6 6 0 0 1 6 6v1"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M19 14a6 6 0 0 1 3 5v2"/>',
 "chart": '<path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/>',
 "clipboard": '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 2h6v4H9zM9 11h6M9 15h6"/>',
 "shield": '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/>',
 "heart": '<path d="M12 21s-8-5.2-8-11a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 10c0 5.8-8 11-8 11z"/>',
 "pulse": '<path d="M2 12h4l2-6 4 12 3-9 2 3h5"/>',
 "book": '<path d="M3 4h6a3 3 0 0 1 3 3v13a2 2 0 0 0-2-2H3zM21 4h-6a3 3 0 0 0-3 3v13a2 2 0 0 1 2-2h7z"/>',
 "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
 "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
 "doc": '<path d="M6 2h9l5 5v15H6z"/><path d="M14 2v6h6M9 13h7M9 17h7"/>',
 "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1"/>',
 "search": '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.5-4.5"/>',
 "pill": '<path d="M10.5 20.5a5 5 0 0 1-7-7l10-10a5 5 0 0 1 7 7z"/><path d="m8.5 8.5 7 7"/>',
 "steth": '<path d="M5 3v6a4 4 0 0 0 8 0V3M9 13v2a5 5 0 0 0 10 0v-2"/><circle cx="19" cy="11" r="2"/>',
 "bulb": '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.8.8 1 1.5 1 2.5h6c0-1 .2-1.7 1-2.5A6 6 0 0 0 12 3z"/>',
 "arrow": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
 "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
 "warn": '<path d="M12 3 2 21h20z"/><path d="M12 10v5M12 18h.01"/>',
 "question": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.5 2.5 0 1 1 3.5 2.3c-.7.4-1 1-1 1.7M12 17h.01"/>',
 "db": '<path d="M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3zM4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
 "plus": '<path d="M12 5v14M5 12h14"/>', "dot": '<circle cx="12" cy="12" r="4"/>',
 "bone": '<path d="M7 7a2.5 2.5 0 1 0-3.5 3.5L7 14l3 3 3.5 3.5A2.5 2.5 0 1 0 17 17l-3-3-3-3z"/>',
 "money": '<circle cx="12" cy="12" r="9"/><path d="M14.5 9a2.5 2 0 0 0-5 0c0 3 5 1.5 5 4.5a2.5 2 0 0 1-5 0M12 6v12"/>',
 "layers": '<path d="m12 3 9 5-9 5-9-5z"/><path d="m3 13 9 5 9-5"/>',
 "flag": '<path d="M5 22V3M5 4h13l-2 4 2 4H5"/>',
 "balance": '<path d="M12 3v18M6 21h12M5 7h14M5 7l-3 7a3 3 0 0 0 6 0zM19 7l-3 7a3 3 0 0 0 6 0z"/>',
}
CYCLE = ["c1", "c2", "c3", "c4", "c5"]
def icon(name, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24">{ICONS.get(name, ICONS["dot"])}</svg>'
def circ(name, i, extra=""):
    return f'<div class="circ {CYCLE[i % 5]} {extra}">{icon(name)}</div>'

# ----------------------------------------------------------------------------- fonts
def _mime(p):
    return {".ttf": ("font/ttf", "truetype"), ".otf": ("font/otf", "opentype"), ".woff": ("font/woff", "woff"), ".woff2": ("font/woff2", "woff2")}[p.suffix.lower()]
def _face(family, p, weight, style="normal", urange=None):
    mime, fmt = _mime(p)
    b64 = base64.b64encode(p.read_bytes()).decode()
    ur = f"unicode-range:{urange};" if urange else ""
    return (f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:{style};{ur}"
            f"src:url(data:{mime};base64,{b64}) format('{fmt}');}}")
def font_css(fonts_dir):
    exts = {".ttf", ".otf", ".woff", ".woff2"}
    dirs = [Path(d) for d in ([fonts_dir] if fonts_dir else [])] + [A / "fonts"]
    files = [p for d in dirs if d.is_dir() for p in sorted(d.iterdir()) if p.suffix.lower() in exts]
    def find(sub, bold=None, ital=None):
        for p in files:
            n = p.stem.lower().replace(" ", "").replace("-", "").replace("_", "")
            if sub not in n: continue
            isb = any(k in n for k in ("bold", "bd", "700"))
            isi = any(k in n for k in ("italic", "ital", "oblique")) or n.endswith(("it", "bi", "i")) and "times" in n and n[-1] == "i"
            if bold is not None and isb != bold: continue
            if ital is not None and isi != ital: continue
            return p
    css, used = [], {}
    fa_r, fa_b = find("nazanin", False), find("nazanin", True)
    if fa_r:
        used["persian"] = "B Nazanin (user-supplied)"
    else:
        fa_r, fa_b = find("naskh", False), find("naskh", True)
        used["persian"] = "Noto Naskh Arabic (FALLBACK - B Nazanin file not found)"
    css.append(_face("B Nazanin", fa_r, 400)); css.append(_face("B Nazanin", fa_b or fa_r, 700))
    en = {}
    for b in (False, True):
        for i in (False, True):
            en[(b, i)] = find("times", b, i) or find("tinos", b, i)
    used["english"] = "Times New Roman (user-supplied)" if find("times") else "Tinos (metric clone of Times New Roman, FALLBACK)"
    rng = "U+0021-007E,U+00A0-00FF,U+2018-201D"
    for (b, i), p in en.items():
        if p: css.append(_face("Times New Roman", p, 700 if b else 400, "italic" if i else "normal", rng))
    return "\n".join(css), used

# ----------------------------------------------------------------------------- layouts
def lead(d):
    return f'<div class="lead">{rich(d["lead"])}</div>' if d.get("lead") else ""

def L_cards(d):
    its = d["items"]; n = len(its)
    inner = "".join(
        f'<div class="cardx">{circ(it.get("icon","dot"), i)}<h3>{rich(it.get("title",""))}</h3>'
        + (f'<p class="t">{rich(it["text"])}</p>' if it.get("text") else "") + "</div>" for i, it in enumerate(its))
    if n <= 4:
        return lead(d) + f'<div class="row">{inner}</div>'
    return lead(d) + f'<div class="grid" style="grid-template-columns:repeat({3 if n in (5,6,9) else 4},1fr)">{inner}</div>'

def L_stats(d):
    out = []
    for i, it in enumerate(d["items"]):
        val = fad(it.get("value", ""))
        if it.get("percent") is not None:
            C = 2 * math.pi * 42; dash = C * max(0, min(100, float(it["percent"]))) / 100
            col = ["var(--p1)", "var(--p3)", "var(--p4)", "var(--teal)"][i % 4]
            svg = (f'<svg viewBox="0 0 100 100"><circle class="track" cx="50" cy="50" r="42" fill="none" stroke-width="11"/>'
                   f'<circle cx="50" cy="50" r="42" fill="none" stroke="{col}" stroke-width="11" stroke-linecap="round" '
                   f'stroke-dasharray="{dash:.1f} {C:.1f}" transform="rotate(-90 50 50)"/>'
                   f'<text x="50" y="58" text-anchor="middle" class="v">{html.escape(val)}</text></svg>')
        else:
            svg = f'<div class="circ {CYCLE[i%5]}" style="width:7em;height:7em;font-size:1.25em;font-weight:700">{html.escape(val)}</div>'
        out.append(f'<div class="ring">{svg}<h3>{rich(it.get("label",""))}</h3>'
                   + (f'<p class="t">{rich(it["text"])}</p>' if it.get("text") else "") + "</div>")
    return lead(d) + f'<div class="ringwrap">{"".join(out)}</div>'

def L_bars(d):
    rows = []
    for it in d["items"]:
        v = float(it["value"]); disp = it.get("display") or f"{it['value']}٪"
        rows.append(f'<div class="bar"><div>{rich(it["label"])}</div><div class="tr"><div class="fl" style="width:{max(2,min(100,v))}%"></div></div>'
                    f'<div class="val">{rich(disp)}</div></div>')
    return lead(d) + f'<div class="bars">{"".join(rows)}</div>'

def L_steps(d):
    out = []
    for i, it in enumerate(d["items"]):
        mark = icon(it["icon"]) if it.get("icon") else html.escape(fad(i + 1))
        out.append(f'<div class="step"><div class="circ {CYCLE[i%5]}">{mark}</div><h3>{rich(it.get("title",""))}</h3>'
                   + (f'<p class="t">{rich(it["text"])}</p>' if it.get("text") else "") + "</div>")
    return lead(d) + f'<div class="steps">{"".join(out)}</div>'

def L_hub(d):
    its = d["items"]; h = (len(its) + 1) // 2
    def col(sub, off):
        return '<div class="col">' + "".join(
            f'<div class="cardx hz">{circ(it.get("icon","dot"), i+off)}<div><h3>{rich(it.get("title",""))}</h3>'
            + (f'<p class="t">{rich(it["text"])}</p>' if it.get("text") else "") + "</div></div>" for i, it in enumerate(sub)) + "</div>"
    return lead(d) + f'<div class="hub">{col(its[:h],0)}<div class="mid">{rich(d.get("center",""))}</div>{col(its[h:],h)}</div>'

FARROW = '<div class="farrow"><svg class="ic" style="transform:rotate(-90deg);width:1.2em;height:1.2em" viewBox="0 0 24 24">' + ICONS["arrow"] + "</svg></div>"
def L_flow(d):
    parts = []
    for i, it in enumerate(d["items"]):
        if i: parts.append(FARROW)
        t = it if isinstance(it, str) else it.get("title", "")
        x = "" if isinstance(it, str) else it.get("text", "")
        parts.append(f'<div class="fbox"><div class="circ {CYCLE[i%5]}">{html.escape(fad(i+1))}</div><div><b>{rich(t)}</b>'
                     + (f' <span class="t" style="font-size:.86em;color:var(--muted)">— {rich(x)}</span>' if x else "") + "</div></div>")
    return lead(d) + f'<div class="flow">{"".join(parts)}</div>'

def L_callout(d):
    ch = "".join(f'<span class="chip">{rich(c)}</span>' for c in d.get("items", []))
    return lead(d) + f'<div class="callout">{rich(d["text"])}</div>' + (f'<div class="chips">{ch}</div>' if ch else "")

def L_bullets(d):
    its = d["items"]; lis = []
    for i, it in enumerate(its):
        if isinstance(it, str): t, x, ic = it, "", d.get("icon", "check")
        else: t, x, ic = it.get("title", ""), it.get("text", ""), it.get("icon", d.get("icon", "check"))
        lis.append(f'<li>{circ(ic, i)}<div>{("<b>"+rich(t)+"</b>") if x else rich(t)}{(" "+rich(x)) if x else ""}</div></li>')
    return lead(d) + f'<ul class="bl{" two" if len(its)>5 else ""}">{"".join(lis)}</ul>'

def _panel(p, ic, style):
    li = "".join(f'<li>{icon(ic)}<div>{rich(x if isinstance(x,str) else x["text"])}'
                 + (f'<small>{rich(x["note"])}</small>' if isinstance(x, dict) and x.get("note") else "") + "</div></li>" for x in p["items"])
    return f'<div class="panel {style}"><h3>{icon(p.get("icon","dot"))}{rich(p["title"])}</h3><ul>{li}</ul></div>'
def L_compare(d):
    return lead(d) + f'<div class="cols2">{_panel(d["left"],"dot",d["left"].get("style","blue"))}{_panel(d["right"],"dot",d["right"].get("style","teal"))}</div>'

def L_table(d):
    th = "".join(f"<th>{rich(c)}</th>" for c in d["columns"])
    tr = "".join("<tr>" + "".join(f"<td>{rich(c)}</td>" for c in r) + "</tr>" for r in d["rows"])
    return lead(d) + f'<table class="dt"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'

LAYOUTS = dict(cards=L_cards, stats=L_stats, bars=L_bars, steps=L_steps, hub=L_hub, flow=L_flow,
               callout=L_callout, bullets=L_bullets, compare=L_compare, table=L_table)

# ----------------------------------------------------------------------------- fixed-section renderers
def target_svg():
    return ('<svg class="tg" viewBox="0 0 120 120"><circle cx="60" cy="60" r="56" fill="var(--soft)" stroke="var(--line)" stroke-width="2"/>'
            '<circle cx="60" cy="60" r="44" fill="var(--p4)"/><circle cx="60" cy="60" r="31" fill="var(--card)"/><circle cx="60" cy="60" r="21" fill="var(--p2)"/>'
            '<circle cx="60" cy="60" r="10" fill="var(--card)"/><circle cx="60" cy="60" r="5" fill="var(--p1)"/>'
            '<path d="M60 60 100 20" stroke="var(--p1)" stroke-width="3.5" stroke-linecap="round"/><path d="M100 20l1-11M100 20l11-1M94 26l1-11M94 26l11-1" stroke="var(--p1)" stroke-width="3" stroke-linecap="round"/></svg>')

def R_main_aim(d):
    return f'<div class="mainaim">{target_svg()}<div class="txt">{rich(d["text"])}</div></div>'

def R_aims(items, start):
    rows = "".join(f'<div class="aim"><div class="circ {CYCLE[(start+i)%5]}">{html.escape(fad(start+i+1))}</div><div>{rich(t)}</div></div>' for i, t in enumerate(items))
    return f'<div class="aims">{rows}</div>'

def R_criteria_panels(c, only=None):
    inc = _panel({"title": "معیارهای ورود", "items": c["inclusion"], "icon": "check"}, "check", "good")
    exc = _panel({"title": "معیارهای خروج", "items": c["exclusion"], "icon": "x"}, "x", "bad")
    if only == "inclusion": return f'<div style="max-width:760px;margin:auto;width:100%">{inc}</div>'
    if only == "exclusion": return f'<div style="max-width:760px;margin:auto;width:100%">{exc}</div>'
    return f'<div class="cols2">{inc}{exc}</div>'

def R_variables(rows):
    def badge(r):
        c = "b-ind" if "مستقل" in r else "b-dep" if "وابسته" in r else "b-oth"
        return f'<span class="badge {c}">{rich(r)}</span>'
    tr = "".join(f'<tr><td class="l"><b>{rich(v["name"])}</b></td><td>{badge(v["role"])}</td><td>{rich(v["type"])}</td><td class="l">{rich(v["measurement"])}</td></tr>' for v in rows)
    th = "".join(f"<th>{t}</th>" for t in ("عنوان متغیر", "نقش متغیر", "نوع متغیر", "نحوه اندازه گیری"))
    return f'<table class="dt"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'

def R_literature(rows):
    tr = "".join(f'<tr><td class="au"><span class="en">{html.escape(r["author"])}</span></td><td>{rich(r["country_year"])}</td><td class="l">{rich(r["notes"])}</td></tr>' for r in rows)
    th = "".join(f"<th>{t}</th>" for t in ("نویسنده", "کشور و سال", "نکات"))
    return f'<table class="dt lit"><colgroup><col style="width:20%"><col style="width:17%"><col></colgroup><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'

def R_gantt(g):
    n = int(g["periods"]); unit = g.get("unit", "ماه"); tasks = g["tasks"]
    cols = f"grid-template-columns:minmax(0,{'30%' if n>12 else '34%'}) repeat({n},minmax(0,1fr));"
    cells = [f'<div class="h nm" style="justify-content:center">فعالیت</div>'] + [f'<div class="h">{html.escape(fad(i+1))}</div>' for i in range(n)]
    for k, t in enumerate(tasks):
        cells.append(f'<div class="nm">{rich(t["name"])}</div>')
        for i in range(1, n + 1):
            on = int(t["start"]) <= i <= int(t["end"])
            cells.append(f'<div class="{"on a"+str(k%5+1) if on else ""}"></div>')
    return (f'<div class="lead" style="margin:0">{rich("واحد زمان: " + unit)}</div>'
            f'<div class="gantt" style="{cols}">{"".join(cells)}</div>')

# ----------------------------------------------------------------------------- shell
def banner(uni, logo, sec_title, idx, total):
    logo_html = f'<div class="logo"><img src="{logo}" alt=""></div>'
    ctrls = ('<div class="ctrls">'
             '<button data-act="theme" title="تم"><svg viewBox="0 0 24 24"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>'
             '<button data-act="fs" title="تمام صفحه"><svg viewBox="0 0 24 24"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button>'
             '<button data-act="prev"><svg viewBox="0 0 24 24"><path d="m9 6 6 6-6 6"/></svg></button>'
             '<button data-act="next"><svg viewBox="0 0 24 24"><path d="m15 6-6 6 6 6"/></svg></button></div>')
    return (f'<div class="banner">{logo_html}<div class="uni">{rich(uni)}</div><div class="bsec">{rich(sec_title)}</div>'
            f'{ctrls}<div class="counter">{fad(idx+1)} / {fad(total)}</div></div>')

MENU_LABEL = {"criteria": "معیارهای ورود و خروج"}

def build(content, fonts_dir, theme):
    rep = {"skipped": {}, "warnings": [], "errors": [], "fonts": {}}
    meta = content.get("meta", {})
    missing = {k: v for k, v in (content.get("missing") or {}).items()}
    def has(k):
        if k in missing: rep["skipped"][k] = missing[k]; return False
        v = content.get(k)
        if v in (None, [], {}, ""): rep["skipped"][k] = "section absent in content.json"; return False
        return True

    for k in ("title", "university", "logo"):
        if not meta.get(k): rep["errors"].append(f"meta.{k} is missing (ask the user / extract it from the proposal)")
    logo_uri = ""
    if meta.get("logo"):
        lp = Path(meta["logo"])
        if not lp.exists(): rep["errors"].append(f"logo file not found: {lp}")
        else:
            mt = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".svg": "image/svg+xml", ".webp": "image/webp"}.get(lp.suffix.lower(), "image/png")
            logo_uri = f"data:{mt};base64," + base64.b64encode(lp.read_bytes()).decode()

    S = []  # slides: dict(sec, title, inner)
    def add(sec, title, inner): S.append(dict(sec=sec, title=title, inner=inner))

    if has("problem"):
        P = content["problem"]
        if not 3 <= len(P) <= 4: rep["errors"].append(f"problem must have 3-4 slides, got {len(P)}")
        for i, d in enumerate(P):
            if d.get("layout") not in LAYOUTS: rep["errors"].append(f"problem[{i}] bad layout {d.get('layout')!r}"); continue
            add("problem", f"بیان مسئله - {i+1}", LAYOUTS[d["layout"]](d))
    if has("main_aim"):
        add("main_aim", "هدف اصلی", R_main_aim(content["main_aim"]))
    if has("sub_aims"):
        items = content["sub_aims"]
        two = len(items) > 5 or sum(len(x) for x in items) > 650
        chunks = [items[:(len(items)+1)//2], items[(len(items)+1)//2:]] if two and len(items) > 1 else [items]
        off = 0
        for ch in chunks:
            add("sub_aims", "اهداف فرعی", R_aims(ch, off)); off += len(ch)
    if has("criteria"):
        c = content["criteria"]; inc, exc = c.get("inclusion") or [], c.get("exclusion") or []
        if not inc or not exc:
            rep["skipped"]["criteria"] = "inclusion or exclusion list empty/missing"
            for k in ("inclusion", "exclusion"):
                if c.get(k): rep["warnings"].append(f"criteria.{k} present but the other list is missing -> whole criteria slide skipped")
        elif len(inc) + len(exc) <= 12 and max(len(inc), len(exc)) <= 7:
            add("criteria", "معیارهای ورود و خروج", R_criteria_panels(c))
        else:
            add("criteria", "معیارهای ورود", R_criteria_panels(c, "inclusion"))
            add("criteria", "معیارهای خروج", R_criteria_panels(c, "exclusion"))
    if has("variables"):
        v = content["variables"]
        for i in range(0, len(v), 5):
            add("variables", "متغیرهای مطالعه", R_variables(v[i:i+5]))
    if has("methodology"):
        M = content["methodology"]
        if len(M) not in (2, 4): rep["errors"].append(f"methodology must have 2 or 4 slides, got {len(M)}")
        for i, d in enumerate(M):
            if d.get("layout") not in LAYOUTS: rep["errors"].append(f"methodology[{i}] bad layout {d.get('layout')!r}"); continue
            add("methodology", f"روش شناسی - {i+1}", LAYOUTS[d["layout"]](d))
    if has("limitations"):
        d = content["limitations"]
        if isinstance(d, list): d = {"layout": "bullets", "items": d, "icon": "warn"}
        add("limitations", "محدودیت ها", LAYOUTS[d.get("layout", "bullets")](d))
    if has("ethics"):
        e = content["ethics"]; items = e if isinstance(e, list) else e["items"]
        add("ethics", "نکات اخلاقی", L_bullets({"items": items, "icon": "shield"}))
    if has("literature"):
        lit = content["literature"]
        if len(lit) > 6: rep["errors"].append("literature: max 6 papers")
        if not any("ایران" in r["country_year"] for r in lit) or all("ایران" in r["country_year"] for r in lit):
            rep["warnings"].append("literature should mix Iranian and foreign studies")
        for r in lit:
            if re.search(r"[\u0600-\u06FF]", r["author"]): rep["errors"].append(f"literature author must be in English: {r['author']!r}")
        add("literature", "مرور متون", R_literature(lit))
    if has("gantt"):
        g = content["gantt"]
        for t in g["tasks"]:
            if not (1 <= int(t["start"]) <= int(t["end"]) <= int(g["periods"])): rep["errors"].append(f"gantt task out of range: {t['name']}")
        add("gantt", "نمودار گانت", R_gantt(g))

    css_fonts, rep["fonts"] = font_css(fonts_dir)
    total = len(S) + 2
    # menu
    order, first = [], {}
    for i, s in enumerate(S):
        if s["sec"] not in first:
            first[s["sec"]] = i + 1; order.append((s["sec"], MENU_LABEL.get(s["sec"]) or s["title"].rsplit(" - ", 1)[0]))
    def menu(active):
        a = "".join(f'<a data-go="{first[k]}" data-sec="{k}" class="{"on" if k==active else ""}"><span class="n">{fad(n+1)}</span>{rich(t)}</a>' for n, (k, t) in enumerate(order))
        return f'<nav class="menu">{a}</nav>'

    uni = meta.get("university", "")
    deco = ('<svg class="deco" viewBox="0 0 1280 720" preserveAspectRatio="none"><path d="M0 560h260l30-90 50 170 50-130 30 50h160l40-110 60 220 60-170 30 60h480" fill="none" stroke="#fff" stroke-width="4"/>'
            '<circle cx="1120" cy="110" r="150" fill="none" stroke="#fff" stroke-width="3"/><circle cx="1120" cy="110" r="95" fill="none" stroke="#fff" stroke-width="2"/>'
            '<circle cx="120" cy="150" r="90" fill="none" stroke="#fff" stroke-width="3"/></svg>')
    people = ""
    for p in meta.get("advisors", []) + [{"role": "دانشجو" if len(meta.get("students", [])) < 2 else "دانشجویان", "name": " و ".join(meta.get("students", []))}]:
        if p.get("name"): people += f'<div class="person"><small>{rich(p["role"])}</small><span>{rich(p["name"])}</span></div>'
    # group advisors vs student rows
    first_slide = (f'<section class="slide" data-sec="first"><div class="hero">{deco}<div class="wrap"><div class="logo"><img src="{logo_uri}" alt=""></div>'
                   f'<div class="uniname">{rich(uni)}</div><div class="rule"></div><h1>{rich(meta.get("title",""))}</h1><div class="people">{people}</div></div></div>'
                   f'<div class="ctrls" style="position:absolute;left:16px;top:14px;z-index:9;opacity:.8">'
                   f'<button data-act="theme"><svg viewBox="0 0 24 24"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>'
                   f'<button data-act="next"><svg viewBox="0 0 24 24"><path d="m15 6-6 6 6 6"/></svg></button></div></section>')
    mid = "".join(
        f'<section class="slide" data-sec="{s["sec"]}">{banner(uni, logo_uri, s["title"].rsplit(" - ",1)[0] if s["sec"] in ("problem","methodology") else s["title"], i+1, total)}'
        f'{menu(s["sec"])}<div class="card"><div class="ttl">{rich(s["title"])}</div><div class="body">{s["inner"]}</div></div></section>'
        for i, s in enumerate(S))
    last = (f'<section class="slide" data-sec="last"><div class="hero thanks">{deco}<div class="wrap"><div class="logo"><img src="{logo_uri}" alt=""></div>'
            f'<h1 class="big">با سپاس از توجه شما</h1><div class="rule"></div><div class="sub">{rich(meta.get("title",""))}</div></div></div>'
            f'<div class="ctrls" style="position:absolute;left:16px;top:14px;z-index:9;opacity:.8">'
            f'<button data-act="theme"><svg viewBox="0 0 24 24"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>'
            f'<button data-act="prev"><svg viewBox="0 0 24 24"><path d="m9 6 6 6-6 6"/></svg></button></div></section>')
    forced = ' data-forced="1"' if theme else ""
    doc = (f'<!doctype html><html lang="fa" dir="rtl" data-theme="{theme or "light"}"{forced}><head><meta charset="utf-8">'
           f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(fad(meta.get("title","")))}</title>'
           f'<style>{css_fonts}\n{(A/"deck.css").read_text(encoding="utf-8")}</style></head><body><div id="viewport"><div id="stage">'
           f'{first_slide}{mid}{last}</div></div><script>{(A/"deck.js").read_text(encoding="utf-8")}</script></body></html>')
    return doc, rep

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("content"); ap.add_argument("--out", required=True)
    ap.add_argument("--fonts-dir"); ap.add_argument("--theme", choices=["light", "dark"])
    ap.add_argument("--report")
    a = ap.parse_args()
    content = json.loads(Path(a.content).read_text(encoding="utf-8"))
    base = Path(a.content).resolve().parent
    if content.get("meta", {}).get("logo") and not Path(content["meta"]["logo"]).is_absolute():
        content["meta"]["logo"] = str(base / content["meta"]["logo"])
    doc, rep = build(content, a.fonts_dir, a.theme)
    if a.report: Path(a.report).write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    print("fonts:", rep["fonts"])
    for k, v in rep["skipped"].items(): print(f"SKIPPED  {k}: {v}")
    for w in rep["warnings"]: print("WARNING ", w)
    for e in rep["errors"]: print("ERROR   ", e)
    if rep["errors"]: sys.exit(2)
    Path(a.out).write_text(doc, encoding="utf-8")
    print(f"wrote {a.out}  ({len(doc)//1024} KB)")

if __name__ == "__main__":
    main()
