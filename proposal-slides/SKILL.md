---
name: proposal-slides
description: Turn a Persian research proposal (PDF or DOCX) into a professional, RTL, single-file HTML slide deck with embedded fonts and dark/light themes, plus a PDF of the same deck. Use whenever the user gives a Persian proposal / پروپوزال / طرح تحقیقاتی / پایان‌نامه proposal and wants slides, a presentation, اسلاید, دفاع از پروپوزال, or "PowerPoint-style" output of it — even if they never say "HTML". Also use for "make slides from this proposal", "defense slides", "proposal presentation in Persian". Skips any proposal section that is missing or flawed and tells the user instead of inventing it.
---

# proposal-slides

Input: one research proposal (`.pdf` or `.docx`), Persian.
Output: `proposal-slides.html` (one self-contained file) + `proposal-slides.pdf` (same deck, 16:9, one page per slide), plus a plain list of any sections that were skipped.

Division of labour — this is why the skill is built the way it is:
- **You** read the proposal and write `content.json` (what each slide says, which graphic fits). That is judgement work.
- **`scripts/build_deck.py`** does everything that must be identical every time: fixed slide titles, banner + sidebar, Persian digits, fonts, themes, graphics, Gantt. Don't hand-write HTML; you would lose consistency and spend your effort on CSS instead of on the proposal.

## Workflow

1. **Extract**: `python scripts/extract_proposal.py INPUT OUTDIR` → `OUTDIR/proposal.txt` and candidate images. Read the whole text. If it is a scan with no text, OCR it (or tell the user you can't).
2. **Logo**: look at the candidate images (Read tool) and pick the university emblem (usually on page 1). No logo found → ask the user for one; the banner needs it. Don't draw a fake emblem.
3. **Find the sections** (names vary: «بیان مسئله»، «اهداف»، «معیارهای ورود/خروج»، «متغیرها»، «روش اجرا»، «محدودیت‌ها»، «ملاحظات اخلاقی»، «مرور متون»، «زمان‌بندی»). For each decide: **present and usable**, or **missing / empty / placeholder text / contradictory / unreadable**. Missing or flawed → do not generate it; put it in `"missing": {"key": "reason"}` (see schema). Never fill a gap from your own knowledge — a slide with invented content in a research proposal is worse than no slide.
4. **Write `content.json`** following `references/content-schema.md` (fields, limits, graphic layouts) and the rules below. For picking graphics read `references/graphics.md`.
5. **Validate**: `python scripts/validate_content.py content.json OUTDIR/proposal.txt` — proves the main aim and sub-aims are verbatim. Fix what it flags (re-copy the text from the proposal; don't "improve" it).
6. **Build**: `python scripts/build_deck.py content.json --out proposal-slides.html`. Exit code 2 = content errors printed; fix and rerun. Fonts: drop `BNazanin*.ttf` and `Times*.ttf` into `assets/fonts/` (or `--fonts-dir`) if the user supplied them; otherwise the build uses open fallbacks and prints it — tell the user.
7. **Export + look**: `python scripts/export_pdf.py proposal-slides.html proposal-slides.pdf --shots shots/` then actually view several screenshots (Read), including a dark-theme check (`--theme dark` to a scratch path). Fix overflow lines it reports (shorten text / split slide). Look for: overflowing text, empty-looking slides, wrong digit style, English author names, logo present.
8. **Deliver** with SendUserFile: the HTML and the PDF. Final message (Persian if the user wrote Persian): one line on what was made; the list of skipped/flawed sections with reasons; whether real B Nazanin/Times fonts were embedded or fallbacks; nothing else.

## Slide inventory (in this order; the script enforces titles)

| # | Slide | Title shown | Notes |
|---|---|---|---|
| 1 | Title (no banner/sidebar) | proposal title | + university logo, advisor(s), student(s). **No date.** |
| 2–4/5 | `problem` | بیان مسئله - ۱ … | 3–4 slides, **no keywords**, summarise faithfully, use graphics |
| – | `main_aim` | هدف اصلی | verbatim text |
| 1–2 | `sub_aims` | اهداف فرعی | **all** verbatim, auto-split in two when long |
| 1–2 | `criteria` | معیارهای ورود و خروج (or ورود / خروج separately) | one slide if both fit, script decides; labels only, no explanations |
| ≥1 | `variables` | متغیرهای مطالعه | table: عنوان، نقش (مستقل/وابسته)، نوع، نحوه اندازه گیری — nothing else |
| 2 or 4 | `methodology` | روش شناسی - ۱ … | |
| 1 | `limitations` | محدودیت ها | |
| 1 | `ethics` | نکات اخلاقی | all points as bullets |
| 1 | `literature` | مرور متون | ≤6 papers, mix Iranian + foreign; نویسنده / کشور و سال / نکات |
| 1 | `gantt` | نمودار گانت | |
| last | Thanks (no banner/sidebar) | با سپاس از توجه شما | + proposal title |

Not generated, ever: a slide for تعریف واژگان علمی و اصطلاحات (definitions), a references slide, keywords in بیان مسئله, creative slide titles (titles are exactly the table above — the script sets them, so don't try to override).

## Content rules that are easy to get wrong

- **Verbatim sections**: هدف اصلی and اهداف فرعی are copied character-for-character (same order, same wording). The validator checks it.
- **Criteria**: keep every criterion, shorten each to its label: «رضایت آگاهانه: تمایل بیمار به شرکت … فرم رضایت‌نامه» → «رضایت آگاهانه». Keep a few words only when they carry the meaning: «سطح آمپوتاسیون (بر اساس طبقه بندی ایشیکاوا)», age ranges, cut-offs.
- **Variables**: one row per variable with exactly `name, role, type, measurement`. Roles in Persian: مستقل / وابسته.
- **Literature**: authors in English/Latin letters, even Iranian authors (transliterate: «رضایی و همکاران» → `Rezaei et al.`). Choose ≤6 papers that are in the proposal's own literature review, mixing Iranian and foreign. «کشور و سال» in Persian words and year (Iranian studies in Shamsi as given, foreign as given).
- **Numbers**: write digits any way you like — the build converts them to Persian digits. Exception: wrap real formulas in `$…$` (e.g. `$n=2σ^2(Z_1+Z_2)^2/d^2$`); only inside those the digits stay Latin. Don't wrap ordinary terms like SF-36 (they'd come out Latin; that's wrong for this deck).
- **English text** (author names, abbreviations, drug names) can be typed inline; the build wraps it in Times New Roman, LTR.
- **Problem statement graphics**: only put numbers/percentages in stat rings or bars that the proposal actually states. No stats in the proposal → use `cards`, `hub`, `callout`, `bullets`.
- **Density**: slides are read from the back of a room: ≤ ~45 words of body text per slide, short phrases, never copy paragraphs. The sizes are tuned for that; if `export_pdf.py` says text shrank below ~62%, cut text.
- Use at least one non-text graphic (rings, bars, steps, hub, cards, compare, flow) on most content slides — vary layouts across consecutive slides.

## Skipped or flawed sections

Examples of "flawed": section absent; heading with no content; template placeholder text («متن خود را بنویسید»); inclusion criteria given but no exclusion criteria; Gantt without durations; main aim contradicting the title. Skip, record, and report. The sidebar and numbering adapt automatically. If fewer than 3 problem-statement slides' worth of material exists (or the methodology can't fill 2 slides), treat that whole section as flawed rather than padding it.

## Files

- `scripts/extract_proposal.py`, `validate_content.py`, `build_deck.py`, `export_pdf.py`
- `references/content-schema.md` — exact JSON fields and limits
- `references/graphics.md` — which layout for which kind of content (derived from the user's reference screenshots), palette and design rules
- `assets/deck.css`, `assets/deck.js` — theme + navigation (keyboard: ←/→, F fullscreen, T theme); `assets/fonts/` — embedded-font sources; `assets/examples/` — sample `content.json`, sample logo, reference screenshots of the intended look
