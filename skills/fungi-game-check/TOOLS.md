# Touch tests, screenshots and logs on the Simulator

For agents that need to tap, swipe, screenshot or read logs in the game on the iPhone 16 Simulator (`YOUR-SIMULATOR-ID`, bundle `com.thundergrouse.mushroomgame`). Start the game first with `zsh scripts/sim.zsh <tab>` (it leaves the game running in test mode, sound off). Hold the lock for a long touch session: `zsh scripts/lock.zsh run touch-test <cmd>`.

Checked 29 Oct 2026 against the published package files of mobilebuildmcp 2.7.1 (README, tool manifests, code), unpacked in a scratch folder. Nothing was installed.

## 1. MobileBuildMCP 2.7.1 (Sentry, github getsentry/MobileBuildMCP, formerly XcodeBuildMCP)

### What it is
One npm package with two faces: an MCP server (`mobilebuildmcp mcp`) and a shell CLI (`mobilebuildmcp <workflow> <tool> --flags`). MIT. Node 18+, Xcode 16+, macOS 14.5+.

### (i) Limiting the tool groups
Tool groups are called **workflows**. The env var `MOBILEBUILDMCP_ENABLED_WORKFLOWS` takes a comma list (read in `build/utils/config-store.js`). The groups in 2.7.1: `simulator`, `ui-automation`, `simulator-management`, `device`, `debugging`, `coverage`, `macos`, `swift-package`, `project-discovery`, `project-scaffolding`, `utilities`, `xcode-ide`, plus `session-management`, `doctor` and `workflow-discovery`, which add themselves.

There is **no separate "logging" group in 2.7.1**: `launch_app_sim` captures the app's runtime log by itself and returns the log file path. So "build, test, UI automation and logs" = **`simulator,ui-automation`**:
- `simulator`: list/boot/open sims, build_sim, build_run_sim, test_sim, install, launch (with logs), stop, screenshot, snapshot_ui, record_sim_video, schemes, build settings, coverage.
- `ui-automation`: snapshot_ui, wait_for_ui, tap, touch, long_press, swipe, drag, gesture, button, key_press, key_sequence, type_text, batch, screenshot.
- Add `device` later only if agents should build, test and launch on Luke's iPhone through it (it has no touch tools for the phone).

Telemetry: it reports runtime errors to Sentry unless `MOBILEBUILDMCP_SENTRY_DISABLED=true`.

### The project config (NOT written yet: blocked, see below)
Intended `app/.mcp.json`: a project-scoped server that Claude Code offers to enable the next time a session opens in `app/`:

```json
{
  "mcpServers": {
    "mobilebuildmcp": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "mobilebuildmcp@2.7.1", "mcp"],
      "env": {
        "MOBILEBUILDMCP_ENABLED_WORKFLOWS": "simulator,ui-automation",
        "MOBILEBUILDMCP_SENTRY_DISABLED": "true",
        "MOBILEBUILDMCP_PROJECT_PATH": "MushroomGame.xcodeproj",
        "MOBILEBUILDMCP_SCHEME": "MushroomGame",
        "MOBILEBUILDMCP_SIMULATOR_ID": "YOUR-SIMULATOR-ID",
        "MOBILEBUILDMCP_BUNDLE_ID": "com.thundergrouse.mushroomgame"
      }
    }
  }
}
```

Adding an MCP server and running the package through npx both need the owner's OK: they can paste the block above into `app/.mcp.json`. Remember the one-heavy-job rule: its build tools do not know about our lock, so prefer `sim.zsh` for builds and use the MCP for touch.

### (ii) CLI mode: yes
Every tool not marked MCP-only is also a shell command. The CLI starts a small per-workspace background helper for stateful jobs (log capture, UI snapshots). Shape: `mobilebuildmcp <workflow> <command> --<flag> value`; flags are the tool's parameter names (yargs accepts `--simulator-id` and `--simulatorId`). Discover with `mobilebuildmcp tools` and `mobilebuildmcp <workflow> <command> --help`. Without a global install, put `npx -y mobilebuildmcp@2.7.1` in front.

Commands for this game (NOT yet run here: npx was refused, see above; check each with `--help` on first use):

```zsh
M="npx -y mobilebuildmcp@2.7.1"; SIM=YOUR-SIMULATOR-ID
export MOBILEBUILDMCP_SENTRY_DISABLED=true
$M simulator list                                         # list simulators (the harmless first call)
$M simulator snapshot-ui --simulator-id $SIM              # accessibility tree with elementRefs (e.g. tab.lab, map.zone.3)
$M ui-automation tap --simulator-id $SIM --element-ref <ref from snapshot-ui>
$M ui-automation swipe --simulator-id $SIM --within-element-ref <ref> --direction left --distance 0.6
$M ui-automation drag --simulator-id $SIM --element-ref <ref> --direction up --distance 0.4
$M ui-automation long-press --simulator-id $SIM --element-ref <ref> --duration 800
$M ui-automation gesture --simulator-id $SIM --preset scroll-down
$M simulator screenshot --simulator-id $SIM --return-format path
$M simulator launch-app --simulator-id $SIM --bundle-id com.thundergrouse.mushroomgame   # the result names the runtime log file
```

**Important limit:** in 2.7.1 tap, swipe, drag, long-press and touch all aim at an **elementRef from snapshot_ui**, not at x/y points. Only things with an accessibility element can be touched. SwiftUI buttons and tabs have them (`tab.forest`, `tab.lab`, `tab.garden`, `tab.guide`, `tab.market`, `map.zone.<n>`, `zone.back`, `debug.ff12h`...). SpriteKit nodes only have them where the game adds them (`forest.find.<n>`, `forest.viewpoint.<n>`, `closeup.find.<n>`; grep `accessibilityIdentifier` and the F9 list in `App/Checks/run.sh`). A sprite without one cannot be tapped this way: use AXe by coordinates (below) or a test-mode hook.

### (iii) UI automation needs AXe: bundled
The package ships its own AXe binary (`bundled/axe` plus frameworks), so no brew install is needed. Otherwise it looks for `MOBILEBUILDMCP_AXE_PATH` or `axe` on PATH (`brew tap cameroncooke/axe && brew install axe`). AXe is not installed on this Mac outside the package.

## 2. Without MobileBuildMCP (works today in any session)

| Need | Command |
|---|---|
| Screenshot | `xcrun simctl io YOUR-SIMULATOR-ID screenshot out.png` (sim.zsh does every tab) |
| Launch on a screen | `xcrun simctl launch --terminate-running-process <udid> com.thundergrouse.mushroomgame -testMode -soundOff -tab lab` (+ `-shot <id>`, `-zone <n>`, `-night`, `-rain`, `-debugSheet`) |
| Log | `zsh scripts/logs.zsh [minutes]`: the game's log errors and faults plus crash reports, summarised (tested 29 Oct) |
| Leave and reopen the app | `xcrun simctl launch <udid> com.apple.Preferences`, then `xcrun simctl launch <udid> com.thundergrouse.mushroomgame -testMode -soundOff` (without `--terminate-running-process` it comes back from the background) |
| Random play (taps, picks, crosses, sells) | the seeded monkey flows: `zsh scripts/quick.zsh app monkey` |
| Scripted picks and turning | test-mode hooks: `-pickScript`, `-pickAt <ms>`, `-pickHold`, `-autoTurn <deg/s>`, `-viewpoint`, `-camera` (see `App/Sources/ShotHook.swift`) |
| Tap or swipe at x/y | not possible with `simctl` alone. Needs AXe (`axe tap -x 200 -y 400 --udid <udid>`, `axe swipe --start-x .. --start-y .. --end-x .. --end-y .. --udid <udid>`; check `axe --help`), after Luke OKs the install (`brew tap cameroncooke/axe && brew install axe`) or the MobileBuildMCP package's bundled copy |

Screen points vs pixels: the iPhone 16 screen is 393 x 852 points; screenshots are 1179 x 2556 pixels (x3).
