---
name: grill-session
description: "Make an answer page Luke fills in on his iPhone: a list of numbered items (pictures, a one-line question, Yes / No / Something else or a multiple choice, a note box for dictation) with a Copy my answers button that gives text to paste on the board as LUKE-ANSWERS-<card>.md. Use for grill rounds, judging pages (engine judge, mockup rounds), 'make me a page to answer on', 'questions for Luke on the phone', or any set of decisions Luke must answer after playing or looking at something. Not for slide decks or long documents."
---

# grill-session

Version 0.3, 6 Nov 2026 (W27 skill review). 0.1 grill rounds 1-3 + W3 engine judge; 0.2 W11 video clips; 0.3 merges the W5 decision-grill fields (ls/v5-game-rules) and the W24/W28 picture-sourcing lessons (ls/v5-pick-v3), and folds every lesson into the rules. Mechanics from design/v4-mockups-v2 (ls/v4-mockups).
After Luke answers: copy every decision row that changes a recipe into that skill's Rules with its V number (CODEBOOK).

## Recipe
1. Write a spec `page.json` next to where the page goes (example: design/engine-judge/page.json). Fields are listed at the top of `make_page.py`: title, h1, intro_html, storage_key (unique per page), answers_name (e.g. LUKE-ANSWERS-W3), optional numbers table, and items.
2. Each item: number `k`, short `title` (goes into the copied text), one plain-words `question`, optional grey `quote` (quote Luke's decision rows, don't reinterpret), optional `lede`, optional `images` (`img/...` relative paths), and `kind`:
   - `yn`: Yes / No / Something else (the default).
   - `choice`: your own `choices`, e.g. ["A", "B", "Neither"].
   Every item has a note textarea.
   Decision grills (W5 mechanics and economy) also use: `why` (one "Why it matters" line), `quote` as a list (one block per quote), `facts` (sourced facts, each ending with a short source in brackets; `facts_heading` renames the list, e.g. "The game today", "My numbers (suggestions)"), and `pick` ("My pick": the manager's recommended answer). Set `"strict": true` in the spec to make the generator refuse an item without `why` and `pick`, or a `choice` item that doesn't have 2-4 named options plus a final "Something else". Their styles are written only when an item uses them, so older pages regenerate byte for byte. `extra_css` adds page-only styles (e.g. the cycle chips on grill-mechanics).
   Write the spec with a small Python script that dumps page.json (Luke's quotes are full of quote marks; shared strings stay consistent). When the real question is "which one", lead with one `choice` item listing the options and make per-option items optional notes. Video items: a poster JPEG in `images`, MP4s in `clips/` (under 20 MB in git), swapped for `<video muted loop playsinline>` in `extra_js`.
3. Images: copy or crop into `img/` beside the page with python3 + PIL (JPEG, each under ~400 KB, about 900 px wide at most). Never hotlink. Wikimedia Commons: search with `filetype:bitmap` in front of the words (plain words return scanned PDFs), sleep 2 s between calls (429 after ~10 quick calls), `iiurlwidth=900` for a ready thumbnail, and take licence + author from `extmetadata` in the same call. Name downloads by number (c00.jpg) with title -> file, licence, author in one meta.json; never build file names from titles. Run `file` on every downloaded "PDF" before pdftotext (some are HTML) and say in the sources which were read directly.
4. Numbers that come later: put them in `numbers.rows`; an empty cell shows the `empty` text (e.g. "measured on the phone"). The table sits between `<!-- NUMBERS -->` comments.
5. `python3 .claude/skills/grill-session/make_page.py page.json index.html`. Re-run after every spec change; never hand-edit the HTML.
6. The page gives: a sticky bar with "Copy my answers" and a live "n of N answered" count; answers saved in localStorage (refresh-safe); Copy writes to the clipboard and, if that fails, shows a readonly textarea (with a Close button, below the sticky bar) with the text selected. The copied text is `# <answers_name>`, `Date: yyyy-mm-dd`, then every item: number, title, Choice, Note (unanswered = "-").

## Rules
- Never use prompt(), alert() or confirm(): the generator refuses to write a page containing them.
- Answers are given on a phone, often by voice: big tap targets (48 px buttons), notes are textareas (never one-line inputs), short plain questions, no jargon or file names in questions.
- Phone first: works at 390 px with no horizontal scroll; light and dark from the same colour tokens; images local and relative; one self-contained HTML file (Google Fonts link is the only outside file).
- One question per item, and its buttons fit it (never Yes/No to "which"). The intro matches the item kinds ("Tap the answer you want" when kinds mix). Pictures that are not the real thing say so in the caption.
- Plain words: each technical word gets a one-line explanation at first use; no bare decision codes (C1, V26) or file names in Luke-facing text.
- Honest quotes: "Your words, <date>" only for his exact words; a logged summary is "Your answer, <date> (as logged)"; second-hand evidence says so in the fact; every number not his is marked "(suggestion)"; check each "My pick" against the other picks before writing.
- Contrast: WCAG 4.5:1 or more for every pressed button and every link in both themes (per-theme tokens --yesbg/--yesink, --nobg/--noink, link tokens light #3E5622, dark #A6CF6E, 2 px underline; a 3 px ink outline on pressed buttons).

## Check (verifier)
- Open the page at 390 px wide (`swift .claude/skills/grill-session/snap.swift <abs page.html> out.png light|dark`: a 390 px WKWebView, ~20 s a theme; there is no node or Chrome on the MacBook), light and dark. snap's `imgs` counts lazy images not yet loaded, so check every `img src` exists on disk separately.
- snap clicks only one button: for a decision grill run a scratch script that clicks every button of every item, types a note, reads each pressed colour's contrast, counts items in the copied text, and re-runs with `navigator.clipboard.writeText` stubbed to reject to prove the fallback box opens.
- Generator changes: regenerate an older page (engine-judge) and `cmp` it against a saved copy (must be identical).
- `document.documentElement.scrollWidth == clientWidth` (no horizontal scroll); every image loads.
- Each answer button toggles on, a second tap toggles off, another button in the item moves the choice; the count updates; typing a note counts.
- Copy my answers: clipboard or the fallback textarea holds the header, the date and all items.
- No console errors; `grep -E 'prompt\(|alert\(|confirm\('` finds nothing; every `img src` exists.
- `grep` the page for decision codes and jargon.

## Lessons (newest last; W3-W28 folded into the recipe, rules and check on 6 Nov, W27)
- 2026-11-05 (W3): the copy textarea shown after a successful copy filled half the sticky bar on a phone; it now shows only when the clipboard fails, capped at 40 % of the screen height.
- 2026-11-06 (W11): Luke answered only the "which one" item of the lookbook and left six per-clip items blank: he answers the decision, not the survey.
- 2026-11-07 (W58, UI lookbook): a lookbook with 86 screens is too long to judge item by item, so the page leads with one "which direction overall" item and every screen item shows "My pick" as the first line under the question; Luke can answer the overall item and only the screens he disagrees with.
- 2026-11-07 (W58): A / B / C / Mix pages: the choices are fixed by the card, so the spec is not `strict` (strict wants a final "Something else"); the note box covers "something else".
- 2026-11-07 (W58): the screen PNGs are 1206x2622 and about 4 MB each; pointing the page straight at them (relative paths into shots/) keeps one source of truth but makes the page heavy on a phone. `loading="lazy"` helps; for a phone-first page, make ~900 px JPEG copies in img/ as the recipe says, and keep the PNG path in the caption.
- 2026-11-07 (W58): put the flow strips as their own items (one per flow) after the screens: a wide strip at half size reads better than six separate shots when the question is "does this flow feel right".
- 2026-11-07 (W58, mini): done for the 15:00 checkpoint: the 900 px JPEG copies (img/, 76 MB for 273 images, vs 819 MB of PNGs) were made after the run with sips `--resampleWidth 900`, formatOptions 85; page.json keeps the PNG path as `full`. Do it inside the assemble step next time.
