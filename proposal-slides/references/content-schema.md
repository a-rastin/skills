# content.json schema

A complete working example: `assets/examples/sample-content.json`. Every top-level key except `meta` is optional; an absent/empty key (or one listed in `missing`) is skipped and reported.

```jsonc
{
  "meta": {
    "title": "عنوان کامل پروپوزال، عیناً",
    "university": "نام دانشگاه",
    "logo": "path/to/logo.png",            // png/jpg/svg; relative to content.json or absolute
    "advisors": [{"role": "استاد راهنما", "name": "..."}, {"role": "استاد مشاور", "name": "..."}],
    "students": ["..."]
  },
  "missing": {"ethics": "بخش ملاحظات اخلاقی در پروپوزال وجود ندارد"},   // sections you decided to skip, with the reason

  "problem":     [ <layout slide>, ... ],  // 3 or 4 slides (error otherwise)
  "main_aim":    {"text": "verbatim"},
  "sub_aims":    ["verbatim 1", "verbatim 2", ...],   // all of them; script splits into 2 slides if long
  "criteria":    {"inclusion": ["رضایت آگاهانه", ...], "exclusion": [...]},   // both lists required
  "variables":   [{"name": "", "role": "مستقل|وابسته", "type": "", "measurement": ""}, ...],   // exactly these 4 keys; 5 rows per slide
  "methodology": [ <layout slide>, ... ],  // 2 or 4 slides (error otherwise)
  "limitations": ["..."]  or <layout slide>,
  "ethics":      ["all points..."],
  "literature":  [{"author": "Smith et al.", "country_year": "آمریکا، 2019", "notes": "..."}],   // max 6, English authors, mix of Iranian/foreign
  "gantt": {"unit": "ماه", "periods": 12, "tasks": [{"name": "...", "start": 1, "end": 3}]}   // 1-based inclusive; ≤ ~8 tasks
}
```

## Layout slides (for `problem`, `methodology`, optionally `limitations`)

`{"layout": NAME, "lead": "optional one-line sentence above the graphic", ...}`

| layout | fields | best for | size |
|---|---|---|---|
| `stats` | `items:[{value:"40%", percent:40, label, text}]` (omit `percent` → plain number badge) | epidemiology / burden numbers stated in the proposal | 2–4 |
| `bars` | `items:[{label, value:0-100, display?}]` | prevalence comparison, share of … | 3–6 |
| `cards` | `items:[{icon, title, text}]` | dimensions of a problem, study components | 2–6 |
| `hub` | `center:"short phrase"`, `items:[{icon,title,text}]` | one concept with 4–6 facets (e.g. quality of life) | 4–6 |
| `steps` | `items:[{icon?, title, text}]` (number shown if no icon) | design → sampling → intervention → measurement | 3–5 |
| `flow` | `items:[{title,text?}]` or strings | long sequential procedure, vertical | 3–6 |
| `compare` | `left/right:{title, style:"blue|teal|good|bad", items:[…]}` | intervention vs control, setting A vs B | 2 panels |
| `callout` | `text`, `items:[chips]` | the research gap / one key sentence | 1 |
| `bullets` | `items:[str or {title,text,icon}]`, `icon` | short lists | ≤8 |
| `table` | `columns:[…]`, `rows:[[…]]` | statistical tests, sampling numbers | ≤6 rows |

Icons: target check x flask user users chart clipboard shield heart pulse book clock calendar globe doc gear search pill steth bulb arrow lock warn question db plus bone money layers flag balance (unknown names fall back to a dot).

Text markup: `**bold**`, `$formula$` (LTR, Latin digits, italic Times). Everything else is converted automatically (Persian digits, English runs in Times New Roman).

Build errors you may see: wrong slide counts, unknown layout, Persian letters in a literature author, Gantt task outside 1…periods, missing meta/logo. Warnings: literature not a mix of Iranian and foreign.
