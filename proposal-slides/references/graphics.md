# Graphics and look

The look follows the user's reference screenshots (`assets/examples/ref-*.png`): a blue medical/academic palette, a rounded white content card on a pale-blue gradient, a dark-blue banner carrying the university emblem, a circle-badge menu, and flat infographics (rings, bars, step lines, icon circles, hubs). The renderer already implements this; this file helps you *choose*.

## Which graphic for which content

| The proposal says… | Use |
|---|---|
| numbers on incidence / prevalence / burden | `stats` (rings, ≤4) or `bars` (comparison ≥4) |
| a multi-dimensional burden (physical, psychological, social, economic) | `cards` or `hub` |
| a gap in the evidence, why this study | `callout` (+ chips naming the gap) |
| what is already known / background facts | `bullets` with short phrases, or `cards` |
| study design, sampling, procedure | `steps` (≤5) or `flow` (vertical, ≤6) |
| two groups / arms | `compare` |
| analysis plan, sample-size formula | `table` or `callout` with `$formula$` |
| limitations | list in `limitations` (auto icons) |

Neighbouring slides should use different layouts; a deck of five identical card rows looks templated.

## Fixed design decisions (don't fight them)

- 16:9, 1280×720 stage, scaled to the window; text shrinks automatically (down to ~45%) before overflow.
- Banner (every slide except first/last): university emblem + university name on the right, section name centre, slide counter + theme / fullscreen / prev / next on the left. Sidebar menu on the right lists sections, current one highlighted; click jumps.
- Themes: light and dark through CSS variables; toggle button or `T`; PDF is exported in light unless `--theme dark`.
- Fonts: Persian text B Nazanin, English Times New Roman (font-face names are literally those; files are embedded as base64). Persian text needs larger sizes than Latin (B Nazanin is small) — the base size is 28px for that reason.
- Colour roles: dark blue = primary titles/headers, mid blue = accents, light blue = fills, teal = “dependent/secondary”, green/red only for include/exclude. Don't add new colours.

## Extending

Add a new layout by writing `L_xxx(d)` in `scripts/build_deck.py` returning HTML built from the existing classes (`.cardx`, `.circ`, `.row`, `.grid`, `.panel`, `.dt`…; sizes in `em` so autofit works) and registering it in `LAYOUTS`. Add its fields to `content-schema.md`.
