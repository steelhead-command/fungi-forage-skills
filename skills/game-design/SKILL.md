---
name: game-design
description: "Research game mechanics from other games and the platform, turn them into proposals for Fungi Forage (or another game), test each proposal with skeptics, and hand Luke a plain write-up plus an answer page. Use when Luke asks what to learn from other games (Hay Day, Stardew, Pokemon GO and so on), for a mechanics teardown, 'what should the beta have', feature ideas for a loop (forage, lab, grow, sell, decorate, collection), iOS feature research for a game, or a 'propose and grill' round. Not for art loops, bug hunts, or building a feature."
---

# game-design

Version 0.1, 7 Nov 2026 (from W60: 83 proposals, 55 kept, 28 dropped, about 190 checked findings, 92 refuted claims).

## Inputs to read first
- The decisions file (for Fungi Forage: handoff/v5/board/DECISIONS-V5.md). V-rows win over any proposal. Quote them; don't reinterpret.
- The real app code for the branch that ships (for V5: wt-v5-demo, FungiV5 and V5Rules), so effort is priced against what exists.
- The dates: TestFlight and store dates, team size (one person).
- Rules: never propose copying another game's art, characters or exact UI (mechanics only); no invented fungus facts; no edibility claims; 4+ rating.

## Method
1. **Angles (research, parallel).** One agent per angle, each reports and never implements:
   - per-game teardowns: loop, timers, layout, rewards, collection, decorating, social/trade, money praised vs hated;
   - platform: new iOS features, App Store rules, age rating, consumer law in the markets (EU/EEA, US, Texas);
   - real-world grounding: sourced facts behind every timer and lab step (university extension, papers, Luke's own source shelf);
   - comparison titles closest to our idea (real-species apps, other mushroom games).
   Every finding carries a source URL, a date, and "why it works or fails".
2. **Adversarial check of findings.** A separate agent re-opens each source and marks claims verified, corrected or refuted. Search-result summaries are not sources. Pages that load by script (Supercell help) need a rendered browser read.
3. **Proposals.** Each proposal names: id, title, our loop, what the player does, borrowed from (mechanic only), our own twist, effort days, risk, ship by date (yes/no), sources.
4. **Skeptic lenses (three per proposal, blind to each other, each tries to refute):**
   - **ship:** can one person build it by the date, checked against the actual code? List what is missing.
   - **risk:** App Store review, age rating, privacy label, dark patterns, gambling, player sentiment.
   - **fit:** does it match the V-rows, the tone, the no-copy and no-invented-facts rules?
   Each returns keep (true/false), verdict, corrected effort, corrected risk. Drop a proposal when two of three refute it; record the reasons.
5. **Completeness loop.** A critic reads all findings and proposals and writes a gap list: loops with no proposal, games or topics with no coverage, weakly sourced claims. Fill the gaps, then re-run the critic. Stop when the critic finds only "recheck" items, or after 4 passes.
6. **Deliver.** A plain write-up (results first, top 10, teardowns, platform, mapping table, dropped with reasons, refuted claims, sources at the end of every section) and a grill page (grill-session skill) with one choice item per kept proposal.

Effort: medium effort for every agent. Use many agents only where they really improve the result (research angles, skeptic panels); do small steps directly.

## Mapping table format
| # | ID | Proposal | Loop | Effort (proposed / skeptics), days | Risk | Skeptics kept it | Ship by date | Recommendation |
|---|---|---|---|---|---|---|---|---|
| 1 | P01 | Example idea | sell | 3 / 3-5 | Medium: save upgrade | 3 of 3 | Yes | **in the beta**: one line of why |

- Effort shows both the proposer's guess and the skeptics' range, never one blended number.
- Risk is one short phrase naming the main cause.
- The recommendation is one of the page's options plus one line of why. Keep the same order as the answer page.
- Generate the table and page.json from one data list (a small Python script) so they never drift.

## Grill page rules (on top of grill-session)
- One `choice` item per kept proposal; options exactly the agreed set (W60: "in the beta" / "after launch" / "no"), recommended option first.
- `lede` = "Recommended: X. Why: one line." `question` = what the player does, in plain words, ending in one question.
- Say in the intro that a blank answer means the recommendation stands.
- Render with make_page.py to a scratch file to check the spec before handing over.

## Lessons (newest last)
- 2026-11-07 (W60), worked: the **ship lens reading the real code** was the most useful check. It found that most proposals assumed parts not built yet, and corrected effort was about 1.5-2x the proposer's guess on average. Rule: give proposers the code facts up front, not only the skeptics.
- 2026-11-07 (W60), worked: the **fit lens caught misread V-rows**, where a proposal misread or quietly overrode a decision. Rule: every V-row a proposal cites must be quoted word for word and checked.
- 2026-11-07 (W60), worked: the **risk lens** turned most "keeps" into "keep with conditions". Collect those conditions once in the write-up instead of repeating them per item.
- 2026-11-07 (W60), worked: the **completeness loop** found that grow timers had no real-world source at all, which became the "in real life" line (G1) and the sourced cultivation facts. Three passes were enough.
- 2026-11-07 (W60), failed: 92 claims were refuted, mostly from search summaries treated as sources, pages that returned 403, and quotes paraphrased by a summary tool. Several WWDC26 session numbers could not be confirmed. Rule: no claim enters a proposal until the checker has opened its page.
- 2026-11-07 (W60), failed: skeptics split 2-1 on 38 of 55 kept proposals, almost always ship vs the other two. "Two keeps" let many 'not by 20 Nov' ideas survive. Rule: keep means "worth doing", and the ship lens alone decides the date column; say so in the table.
- 2026-11-07 (W60), failed: proposals piled up on sell and iOS system features (widgets, Live Activities, Control Center) while forage, the core loop, got few. Rule: set a minimum of 3 proposals per loop before the skeptic round.
- 2026-11-07 (W60), failed: proposers reused other games' structures too closely and called them twists. Rule: the twist must change the mechanic, not just the setting.
