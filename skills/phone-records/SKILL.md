---
name: phone-records
description: "Copy and read Fungi Forage' records off Luke's iPhone when the game crashes, goes black, restarts or runs out of memory on the phone: the system crash and memory-kill (JetsamEvent) files, the game's own speed and memory notes (perf-notes.jsonl) and its save (v5-save.json), then lay the session out as a timed story and turn the save into a Simulator start. Use whenever anyone says the game crashed or went black on the phone, it restarts by itself, 'copy the phone's records', 'read the notes', jetsam, memory kill, or wants Luke's save in a test. Not for measuring frame rate or memory live (phone-perf) or installing a build (fungi-game-check)."
---

# phone-records

Version 0.1, 27 Nov 2026 (mini fixer, W101). First real use: the MacBook front desk, Fri 27 Nov 21:45 (board `sheets/phone-perf-1126/HOW.md`), which found W101's walk-in memory kill in ten minutes.

## Rules
- V160: the game crashed in a forest and came back as a black screen. The player's words say what they saw; the records say why. Read both before guessing.
- V166, Luke 27 Nov: "These skills are supposed to be such that the recipes can be reiterated, and I want to continue working on those skills as we go through this developmental process." Every use adds a dated lesson below.
- Nothing is installed or launched on the phone without Luke's word; copying files off it is read-only.
- Copied files go in a board sheet folder (`sheets/<topic>-<MMDD>/`) with a SUMMARY.md and HOW.md beside them, never into the app repo except as a named test fixture (W101: `FungiV5/UITests/Fixtures/W101-Demo_v5-save.json`).

## Recipe (MacBook, phone plugged in or paired on the same Wi-Fi, unlocked)
1. Device id: `xcrun devicectl list devices`. Run devicectl from a folder without spaces (`cd /tmp`).
2. System records: `xcrun devicectl device info files --device <id> --domain-type systemCrashLogs`. Look for the game's name (a crash) and `JetsamEvent-*.ips` (memory kills; older ones under `Retired/`).
3. Copy one: `xcrun devicectl device copy from --device <id> --domain-type systemCrashLogs --source "<name>" --destination "<folder>/<name>"`.
4. A JetsamEvent file is one header line, then JSON: `processes[]` with `name`, `rpages` (x `pageSize` = bytes), `reason` (set on the killed ones), `states`.
5. The game's own files: `--domain-type appDataContainer --domain-identifier com.thundergrouse.fungifriends`; `Documents/perf-notes.jsonl` (one line per place: memoryMB, availableMB, loadMs, wait = appStart / tapToShown, and "memory warning" lines with what was let go) and `Library/Application Support/FungiV5/Demo/v5-save.json` (demo save) or `.../FungiV5/v5-save.json` (real save). Since W101 a `v5-left-cleanly` file beside the save means the app last left the foreground cleanly.
6. Read the notes as a story (a table: time, place, note, memory MB, free MB, load s): an `appStart` line that follows a low `availableMB` within seconds is a kill; the `place` on the appStart line says where the relaunch landed.
7. Turn the save into a Simulator start: copy it to a test fixture and launch with `-freshSave -demo -saveFrom <path>` (W101 flag).

## Checklist
- [ ] Build and commit on the phone noted (About sheet or the notes' first line).
- [ ] System records listed; game named or not; jetsam files read for the game's name.
- [ ] perf-notes.jsonl and the save copied; SUMMARY.md table written; VERIFIED and GUESS kept apart.
- [ ] Each memory warning line read: what it let go (W101: "nothing let go" on all of them was the bug).
- [ ] Free memory at every walk-in compared with the forest floor (ForestRoom.floorMB, 700 MB [p]).

## Lessons (newest last)
- 2026-11-27 (HOW.md, first use): the notes file answered in ten minutes what a week of Simulator runs could not; copy it at every round.
- 2026-11-27 (W101): no jetsam record named the game although it was killed four times; a foreground app killed for its own limit may leave none. Do not read "no record" as "no kill": read the appStart after low free memory.
- 2026-11-27 (W101): the Simulator gives no free-memory reading (os_proc_available_memory is phone-only), so a memory rule is proved by a unit test with an injected reading plus Luke's next notes, never by the Simulator alone.
