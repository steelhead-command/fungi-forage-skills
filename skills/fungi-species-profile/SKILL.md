---
name: fungi-species-profile
description: "Builds the sourced look-profile of ONE Fungi Forage game species, the first step of the mushroom builder (PLAN section 5): cap diameter and shape, gill attachment / spacing per cm / forking, stem length and width, colours as sRGB hex ranges, surfaces, and its body shape, every number backed by a verbatim quote in a ledger (web, paper or book+page, with licence), Luke's field knowledge as its own labelled source, licensed reference photos downloaded to refs/, and a short 'photos I need' list for Luke. Writes app/Art/finds3d/<species>/profile.json + profile.md and checks them with a validator. Use whenever anyone asks for a species profile, measurements, sizes, proportions, colours or reference photos for a game mushroom before modelling it, or says 'how big is a porcini cap', 'source the chanterelle', 'what photos does Luke need to take', even without saying 'profile'. Not for building the 3D model (fungi-mushroom-builder), judging it (fungi-mushroom-critic), or mating/genetics facts (Context-Library mating/)."
model: sonnet
effort: medium
---

# fungi-species-profile

Version 1.1, 6 Nov 2026 (W27 skill review). V5: the same profile feeds fungi-mushroom-builder and then pick-feel `references/new-find.md`. V41: a species goes only into stands where a source says it grows (the W20 placement sources, tasks/RESULT-W20.md and W20-CHOICE.md on the board): when a profile adds habitat or host words, quote them so the stand finds table can cite them; [p] habitat cells stay off. No invented fungus facts; no edibility or health words.

One call = one species. Output: `app/Art/finds3d/<species_id>/profile.json` (the source of truth), `profile.md` (generated from it, for Luke), and `refs/` (downloaded licensed photos). The species id is the permanent id in `app/Content/species.json` (e.g. `golden_chanterelle`, `porcini`, `indian_oyster`).

`S="$HOME/YOUR-FOLDER/Mushroom-Game/app/.claude/skills/fungi-species-profile/scripts"` (quote it: the path has a space). Run every script as `python3 -I "$S/<script>.py" ...` (stdlib only; `-I` so nothing in a download folder can be imported).

| Script | Does |
|---|---|
| `new_profile.py <id> <body_shape>` | Creates profile.json from `templates/profile.template.json` + empty `refs/`. Never overwrites. |
| `find_photos.py "<Latin name>" [n] [place_id]` | iNaturalist research-grade photos, CC0 / CC BY / CC BY-SA only, as JSON rows to paste into `photos`. |
| `fetch_refs.py <id>` | Downloads listed photos into `refs/` (must be empty or hold only its own files), records file + sha256. |
| `sample_hex.py <photo> x0 y0 x1 y1` | sRGB dark / median / light hex from a box on a photo (fractions of the frame). |
| `check_quotes.py <id> [--write]` | Fetches each web/paper URL and plain-matches the quote word for word. `--write` marks matches. |
| `render_md.py <id>` | Writes profile.md from profile.json. Never hand-edit profile.md. |
| `validate_profile.py <id>` | The gate: PASS / FAIL / WARN lines, exit 1 on any FAIL. |
| `test_validate.py` | Self-test of the validator on a made-up species in a temp folder. Run it after editing any script. |

## Rules (Luke's; never loosened, not even by the self-improvement loop)
- **No invented facts.** Every number and every description cites ledger ids. A value you cannot source stays `null` / empty and goes in `gaps` with what you searched. An honest gap beats a plausible number.
- **A quote you did not read on the page is a fabrication** (source-scout rule). Open the page, copy one or two sentences verbatim, record where. Never paraphrase into the `quote` field.
- **Luke's field knowledge is its own source**: kind `luke_field`, id `L1, L2 ...`, source `Luke (field)`, in his own words. Example from PLAN 5: `Luke (field): chanterelle stem often 2-4 cm, up to 6 cm on big ones`. Only write what Luke said; never put words in his mouth.
- **No edibility, toxicity, taste or medicinal words**, even inside quotes (pick a different sentence). The validator fails on them.
- Photo licences (PLAN 6a): CC0, public domain, Unsplash, Pexels and Luke's own = `texture`; CC BY and CC BY-SA = `look_only`; anything NC, ND or all-rights-reserved is left out.
- Read-only: `app/App`, `app/GameCore`, `app/Content`. Write only inside `app/Art/finds3d/<species_id>/` and this skill's own files. No commits unless the run's plan says so (then via the loop below).

## Steps

**1. Start.** Find the id and Latin name in `app/Content/species.json`. Pick the body shape from PLAN section 5's table (funnel, gilled, inkcap, bolete, tooth_pored, oyster_fan, shelf, odd_form; ask the caller if unsure, default to the closest and say so). Run `new_profile.py`. Fill `region_taxa`: which real taxa the game species stands for (Nordic vs Cascade can differ; `Context-Library/mating/<species>.md` and `Context-Library/cascadia/species-candidates.md` often say, e.g. chanterelle = *C. cibarius* and *C. formosus*). Measure the taxon the game shows; if two taxa, say which each quote is about.

**2. Shelf first, then the web.** Check `~/YOUR-FOLDER/Context-Library` (README rules apply: source + date on every fact) and Luke's notes in the plan/handoff for anything already sourced. Then search, preferring in this order:
1. Species descriptions in monographs, revisions and original or modern taxonomic papers (they give measured ranges, often in mm and gill/ridge spacing);
2. Regional field guides and keys (book + edition + page; ask Luke which guides he owns, he can read a page out);
3. Expert sites with species pages (state the author); shortcut for common gilled species and brackets: Kuo's MushroomExpert page plus First Nature give cap, gill, stem and flesh in one quotable block, usually all quotes in 1-2 fetches);
4. Wikipedia only as a pointer to the source it cites: open that source and quote it instead.

For each number keep units as quoted; the validator accepts cm, mm and inches (and per cm / per 10 mm / per inch for gill counts). If you computed a value (e.g. a spacing from "about 20 ridges on a 5 cm cap"), write the sum in `derivation`; it then shows as a WARN that a person checks. A maximum-only size ("up to 10 cm") fails the validator: leave min/max null, put the quote in a gap.

**3. Gill spacing and forking.** Sources rarely give a count per cm. Never estimate it from a photo yourself. If no quote has a count, leave it a gap and ask Luke in `photos_needed` for an underside close-up **with a ruler**; his count then goes in as an L# note. For funnels say ridges (false gills) vs true gills in `hymenium.type`; for boletes and tooth fungi give pores or teeth per mm/cm the same way.

**4. Photos.** `find_photos.py` for candidates (add an iNaturalist `place_id` to stay regional). **Look at each one** (Read the image) before adding it: aim for top, underside, side, cut, young, and a cluster in habitat. Fill `shows` honestly, number them R1, R2 ..., run `fetch_refs.py`. Wikimedia Commons photos can be added by hand (licence and author from the file page). Luke's own photos: `licence: "Luke"`, `use: "texture"`, local file path in `url`; `fetch_refs.py` copies them into `refs/`.

**5. Colours.** For cap, hymenium and stem: `described_as` = the source's colour words (cited). `hex_range` = at least a dark and a light hex from `sample_hex.py` on a downloaded photo, box wholly on that part, no glare (zsh does not split a quoted box string: pass the four numbers as separate args or use `${=box}`); `hex_from` = the photo ids (or an L# note if Luke gives colours). Use 2+ photos when you can: camera white balance shifts colour. Shade photos cast blue/grey (white, pale and purple caps read grey-blue): sample daylight photos or flag the cast.

**6. Photos I need (for Luke).** A short list (8 or fewer), plain words, one line each: the shot, why, and which field it fills, e.g. "porcini: underside, cut stem, young button". Always at least one item: the shots the web lacks.

**7. Check and write.** `check_quotes.py <id> --write` (a MISS means re-open the page and copy again; a quote that runs across a linked or italic word, e.g. Kuo's "Cap:" labels, glossary links, linked Latin names or units, always misses: quote only a plain-text run and put the text after the link in a second ledger row; paywalled or blocked pages are checked by eye and marked `checked: "by eye"`; books `"by eye p.N"`). Then `render_md.py <id>` and `validate_profile.py <id>` until it says PASS. WARNs are allowed but go in your report.

**Report to the caller** in plain words: what the species looks like by the numbers (with source ids), what is still a gap, Luke's photo list, and the validator's last line. No script names in anything meant for Luke.

## Model and cost
Sonnet at medium effort for the searching and quoting; downloading, rendering and validating are scripts. A blind accuracy check of the profile, if wanted, is fungi-mushroom-critic's job, not this skill's.

## Golden case
`golden_chanterelle`, with Luke's stem note (2-4 cm, up to 6 cm on big ones) as L1. Cheap check for the loop: `test_validate.py` passes, then `validate_profile.py golden_chanterelle` passes with no more WARNs than the last good METRICS row.

## Self-improvement
End every run with the loop in `../SELF-IMPROVE.md` (retro -> LESSONS.md + METRICS.csv, promote, prove on the golden case, commit, prune). Gates and Luke's rules are never changed by it.
