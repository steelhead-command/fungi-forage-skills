import XCTest

/// Drives the installed Fungi Forage game (never edits it). Every launch: -testMode -soundOff -silent.
/// Prints one line per probe: "HUNT|OK|area|what" / "HUNT|BUG|area|what" / "HUNT|CNC|area|what".
final class HuntTouchTests: XCTestCase {
    let bid = "com.thundergrouse.mushroomgame"
    var out: String { ProcessInfo.processInfo.environment["HUNT_OUT"] ?? NSTemporaryDirectory() }

    override func setUp() { continueAfterFailure = true }

    func say(_ v: String, _ area: String, _ what: String) { print("HUNT|\(v)|\(area)|\(what)") }

    func launch(_ extra: [String]) -> XCUIApplication {
        let app = XCUIApplication(bundleIdentifier: bid)
        app.terminate()
        app.launchArguments = ["-testMode", "-soundOff", "-silent"] + extra
        app.launch()
        _ = app.wait(for: .runningForeground, timeout: 20)
        sleep(4)
        return app
    }

    @discardableResult
    func snap(_ name: String) -> String {
        let p = "\(out)/\(name).png"
        try? XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: p))
        return p
    }

    /// What the screen says: every element's id, label, value and enabled flag (frames left out: animation).
    func sig(_ app: XCUIApplication) -> String {
        func walk(_ s: XCUIElementSnapshot?) -> [String] {
            guard let s else { return [] }
            var r = ["\(s.identifier)|\(s.label)|\(String(describing: s.value))|\(s.isEnabled)"]
            for c in s.children { r += walk(c) }
            return r
        }
        let root = try? app.snapshot()
        return walk(root).filter { !$0.hasPrefix("||") }.joined(separator: "\n")
    }

    func el(_ app: XCUIApplication, _ id: String) -> XCUIElement {
        app.descendants(matching: .any).matching(identifier: id).firstMatch
    }

    func fingerTap(_ app: XCUIApplication, _ e: XCUIElement) {
        e.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5)).tap()
    }

    // MARK: Barcode bench: every button must change something.
    func barcodeRound(_ flags: [String], _ tag: String) {
        let probes = ["BARCODE", "BOTH", "lab.barcode.all", "lab.barcode.following", "lab.barcode.previous",
                      "lab.bench.shelf", "lab.bench.breed"]
        for p in probes {
            let app = launch(flags)
            var id = p
            if p == "BARCODE" || p == "BOTH" {
                let suffix = p == "BARCODE" ? ".barcode" : ".both"
                let m = app.descendants(matching: .any).matching(NSPredicate(format: "identifier BEGINSWITH 'lab.strain.' AND identifier ENDSWITH %@", suffix)).firstMatch
                guard m.waitForExistence(timeout: 3) else { say("CNC", "Barcode bench \(tag)", "no \(p) button on screen"); continue }
                id = m.identifier
            }
            let e = el(app, id)
            guard e.waitForExistence(timeout: 3) else { say("CNC", "Barcode bench \(tag)", "no \(id) on screen"); continue }
            let s0 = sig(app), a = snap("bc-\(tag)-\(id)-before")
            let hittable = e.isHittable, enabled = e.isEnabled, f = e.frame
            fingerTap(app, e)
            sleep(2)
            let s1 = sig(app), b = snap("bc-\(tag)-\(id)-after")
            if app.state != .runningForeground { say("BUG", "Barcode bench \(tag)", "game closed after tapping \(id) [\(b)]"); continue }
            let detail = "frame=\(f) hittable=\(hittable) enabled=\(enabled) [\(a) -> \(b)]"
            if s0 != s1 { say("OK", "Barcode bench \(tag)", "\(id) changed the screen \(detail)") }
            else { say("BUG?", "Barcode bench \(tag)", "\(id): no element changed after a tap \(detail)") }
        }
    }

    func testBarcodeShot() { barcodeRound(["-shot", "lab-idle"], "shot") }
    func testBarcodePlay() {
        // ordinary play in test mode: open the Lab tab, go to the Barcode bench
        let app = launch(["-tab", "lab"])
        snap("bc-play-lab-open")
        print("HUNT|INFO|lab tab|\(sig(app).split(separator: "\n").filter { $0.contains("lab.") }.prefix(40).joined(separator: " ; "))")
    }

    // MARK: Breed shelf.
    func shelfItems(_ app: XCUIApplication) -> [XCUIElement] {
        let q = app.descendants(matching: .any).matching(NSPredicate(format: "identifier BEGINSWITH 'lab.breed.shelf.'"))
        return (0..<q.count).map { q.element(boundBy: $0) }
    }

    func testShelf() {
        let A = "Breed shelf"
        var app = launch(["-shot", "lab-breed-one"])
        var items = shelfItems(app); let tray = el(app, "lab.breed.tray")
        guard items.count >= 2, tray.exists else { say("CNC", A, "shelf (\(items.count)) or tray missing"); snap("shelf-missing"); return }
        print("HUNT|INFO|\(A)|\(items.count) strains: " + items.map { "\($0.identifier)@\(Int($0.frame.midX)),\(Int($0.frame.midY)) '\($0.label.prefix(30))'" }.joined(separator: "; "))
        let screenW = app.frame.width
        let overflow = items.contains { $0.frame.maxX > screenW + 1 }
        let firstID = items[0].identifier
        // 1 sideways swipe scrolls
        func x0() -> CGFloat { el(app, firstID).frame.midX }
        func swipeShelf(_ dir: CGFloat) {
            let y = items[0].frame.midY
            let s = app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: dir > 0 ? 330 : 60, dy: y))
            let e = app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: dir > 0 ? 60 : 330, dy: y))
            s.press(forDuration: 0.01, thenDragTo: e, withVelocity: .fast, thenHoldForDuration: 0)
            sleep(1)
        }
        if overflow {
            let before = x0(); swipeShelf(1); let after = x0()
            say(after != before ? "OK" : "BUG", A, "fresh shelf swipe: first strain x \(Int(before)) -> \(Int(after))")
            swipeShelf(-1)
        } else { say("OK", A, "all strains fit; no scroll needed") }

        // 2 hold and drag a free strain onto the tray
        func free(_ app: XCUIApplication) -> XCUIElement? { shelfItems(app).first { !$0.label.contains("on the tray") && $0.isHittable } }
        guard let f = free(app) else { say("CNC", A, "no free strain"); return }
        let fid = f.identifier
        snap("shelf-before-drag")
        f.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5))
            .press(forDuration: 0.6, thenDragTo: tray.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5)),
                   withVelocity: .slow, thenHoldForDuration: 0.2)
        sleep(2)
        let placed = el(app, fid).label.contains("on the tray")
        say(placed ? "OK" : "BUG", A, "hold-drag \(fid) onto tray -> label '\(el(app, fid).label.prefix(60))' tray='\(tray.label)' [\(snap("shelf-after-drag"))]")

        // 3 drags that do not end on the tray, then: does the shelf still scroll, does a tap open the profile, any ghost?
        let variants: [(String, CGVector)] = [("down-off-tray", CGVector(dx: 0, dy: 250)),
                                              ("sideways-along-shelf", CGVector(dx: -150, dy: 0)),
                                              ("tiny-move", CGVector(dx: 4, dy: 3)),
                                              ("up-past-tray", CGVector(dx: 0, dy: -420))]
        for (name, d) in variants {
            app = launch(["-shot", "lab-breed-one"]); items = shelfItems(app)
            guard let g = free(app) else { say("CNC", A, "\(name): no free strain"); continue }
            let gid = g.identifier
            let c = g.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5))
            let clean = snap("shelf-\(name)-0-fresh")
            c.press(forDuration: 0.6, thenDragTo: c.withOffset(d), withVelocity: .slow, thenHoldForDuration: 0.1)
            sleep(2)
            let after = snap("shelf-\(name)-1-afterdrop")
            var notes = ["after drop: \(gid) label '\(el(app, gid).label.prefix(40))'"]
            var bug = false
            if overflow {
                let b0 = x0(); swipeShelf(1); let b1 = x0()
                notes.append("swipe x \(Int(b0))->\(Int(b1))")
                if b1 == b0 { bug = true; notes.append("SHELF DOES NOT SCROLL") }
                swipeShelf(-1)
            }
            fingerTap(app, el(app, gid)); sleep(2)
            let prof = el(app, "lab.profile").exists || el(app, "lab.profile.title").exists
            notes.append("tap -> profile \(prof ? "opened" : "NOT opened")")
            if !prof { bug = true }
            let t = snap("shelf-\(name)-2-aftertap")
            say(bug ? "BUG" : "OK", A, "\(name): " + notes.joined(separator: ", ") + " [\(clean) | \(after) | \(t)]")
        }

        // 4 long press and let go without moving; then 10 fast taps
        app = launch(["-shot", "lab-breed-one"])
        if let g = free(app) {
            g.press(forDuration: 1.0); sleep(2)
            let after = snap("shelf-hold-release")
            let b0 = x0(); if overflow { swipeShelf(1) }; let b1 = x0()
            say(!overflow || b1 != b0 ? "OK" : "BUG", A, "long press + release in place, then swipe x \(Int(b0))->\(Int(b1)) [\(after)]")
        }
        app = launch(["-shot", "lab-breed-one"])
        if let g = free(app) {
            for _ in 0..<10 { g.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5)).tap() }
            sleep(2)
            say(app.state == .runningForeground ? "OK" : "BUG", A, "10 fast taps: state \(app.state.rawValue) [\(snap("shelf-rapid"))]")
        }
    }

    // MARK: tabs and leaving
    func testTabsAndBackground() {
        let app = launch(["-tab", "home"])
        let tq = app.descendants(matching: .any).matching(NSPredicate(format: "identifier BEGINSWITH 'tab.'"))
        let tabs = (0..<tq.count).map { tq.element(boundBy: $0) }
        if tabs.count >= 5 {
            for _ in 0..<3 { for t in tabs { t.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5)).tap() } }
            sleep(2)
            say(app.state == .runningForeground ? "OK" : "BUG", "tab bar", "15 fast switches (\(tabs.map(\.identifier))) [\(snap("tabs-rapid"))]")
        } else { say("CNC", "tab bar", "only \(tabs.count) tabs found") }
        for scr in ["lab-breed-one", "lab-idle"] {
            let a2 = launch(["-shot", scr])
            let s0 = sig(a2), a = snap("bg-\(scr)-before")
            XCUIDevice.shared.press(.home); sleep(3)
            a2.activate(); sleep(3)
            let s1 = sig(a2), b = snap("bg-\(scr)-after")
            say(s0 == s1 ? "OK" : "BUG?", "leave and reopen \(scr)", "elements same: \(s0 == s1) [\(a) -> \(b)]")
        }
    }

    // MARK: Shelf round 2: same-species drag onto the tray, and a long shelf (more strains than the screen).
    func swipeAt(_ app: XCUIApplication, y: CGFloat, left: Bool) {
        let o = app.coordinate(withNormalizedOffset: .zero)
        o.withOffset(CGVector(dx: left ? 330 : 60, dy: y)).press(forDuration: 0.01, thenDragTo: o.withOffset(CGVector(dx: left ? 60 : 330, dy: y)), withVelocity: .fast, thenHoldForDuration: 0)
        sleep(1)
    }
    func closeProfileIfOpen(_ app: XCUIApplication) -> Bool {
        let c = el(app, "lab.profile.close"); if c.exists { fingerTap(app, c); sleep(1); return true }; return false
    }
    func testShelfMatch() {
        let A = "Breed shelf"
        for run in 1...3 {
            let app = launch(["-shot", "lab-breed-one"])
            let s = el(app, "lab.breed.shelf.3"), tray = el(app, "lab.breed.tray")
            guard s.exists, tray.exists else { say("CNC", A, "run \(run): #3 or tray missing"); continue }
            s.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5)).press(forDuration: 0.6, thenDragTo: tray.coordinate(withNormalizedOffset: CGVector(dx: 0.7, dy: 0.5)), withVelocity: .slow, thenHoldForDuration: 0.2)
            sleep(2)
            let ok = el(app, "lab.breed.shelf.3").label.contains("on the tray")
            say(ok ? "OK" : "BUG", A, "run \(run): hold-drag #3 (same species as #7) onto tray -> tray '\(tray.label)' [\(snap("shelf-match-\(run)"))]")
        }
    }
    func openLongShelf() -> XCUIApplication {
        let shot = ProcessInfo.processInfo.environment["LONG_SHOT"] ?? "lab-breed-full"
        return launch(["-shot", shot])
    }
    func testFindLong() {
        for sh in ["lab-breed-full", "lab-breed", "lab-breed-twins", "lab-breed-pair", "lab-breed-ready", "lab-breed-started"] {
            let app = launch(["-shot", sh]); let it = shelfItems(app)
            print("HUNT|INFO|find|\(sh): \(it.count) strains, last maxX \(it.map { Int($0.frame.maxX) }.max() ?? 0)")
        }
    }
    func testLongShelf() {
        let A = "Breed shelf (long)"
        var app = openLongShelf()
        var items = shelfItems(app)
        let W = app.frame.width
        print("HUNT|INFO|\(A)|\(items.count) strains, last x \(items.map { Int($0.frame.maxX) }.max() ?? 0) of \(Int(W)) [\(snap("long-0-open"))]")
        guard items.count >= 2 else { say("CNC", A, "no shelf after Breed bench tap"); return }
        let y = items[0].frame.midY, firstID = items[0].identifier
        func x0() -> CGFloat { el(app, firstID).frame.midX }
        let a0 = x0(); swipeAt(app, y: y, left: true); let a1 = x0()
        say(a1 != a0 ? "OK" : "BUG", A, "fresh swipe x \(Int(a0))->\(Int(a1))")
        let variants: [(String, CGVector)] = [("down-off-tray", CGVector(dx: 0, dy: 250)), ("sideways-along-shelf", CGVector(dx: -150, dy: 0)),
                                              ("diagonal-fast", CGVector(dx: 120, dy: 60)), ("onto-tray", CGVector(dx: 0, dy: 200))]
        for (name, d) in variants { for run in 1...2 {
            app = openLongShelf(); items = shelfItems(app)
            guard let g = items.first(where: { $0.isHittable && $0.frame.midX > 40 && $0.frame.midX < W - 40 }) else { say("CNC", A, "\(name): none"); continue }
            let gid = g.identifier, c = g.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5))
            if name == "diagonal-fast" { c.press(forDuration: 0.35, thenDragTo: c.withOffset(d), withVelocity: .fast, thenHoldForDuration: 0) }
            else { c.press(forDuration: 0.6, thenDragTo: c.withOffset(d), withVelocity: .slow, thenHoldForDuration: 0.1) }
            sleep(2)
            let drop = snap("long-\(name)-\(run)-afterdrop")
            var notes = ["\(gid) '\(el(app, gid).label.prefix(36))'"], bug = false
            if closeProfileIfOpen(app) { notes.append("(drag opened a profile)") }
            let b0 = x0(); swipeAt(app, y: y, left: true); let b1 = x0()
            notes.append("swipe x \(Int(b0))->\(Int(b1))"); if b1 == b0 { bug = true; notes.append("SHELF DOES NOT SCROLL") }
            swipeAt(app, y: y, left: false)
            let t = el(app, gid); fingerTap(app, t); sleep(2)
            let prof = el(app, "lab.profile").exists || el(app, "lab.profile.title").exists
            notes.append("tap -> profile \(prof ? "opened" : "NOT opened")"); if !prof { bug = true }
            say(bug ? "BUG" : "OK", A, "\(name) run \(run): " + notes.joined(separator: ", ") + " [\(drop) | \(snap("long-\(name)-\(run)-aftertap"))]")
        } }
    }
}

extension HuntTouchTests {
    func testStuckAfterDrop() {
        let A = "Breed shelf (after a dropped drag)"
        let variants: [(String, CGVector, Double, XCUIGestureVelocity)] = [
            ("down-off-tray", CGVector(dx: 0, dy: 250), 0.6, .slow), ("sideways-along-shelf", CGVector(dx: -150, dy: 0), 0.6, .slow),
            ("sideways-fast", CGVector(dx: 160, dy: 0), 0.35, .fast), ("up-off-screen", CGVector(dx: 0, dy: -110), 0.6, .slow),
            ("short-hold-quick-flick", CGVector(dx: 0, dy: 300), 0.32, .fast)]
        for (name, d, hold, v) in variants { for run in 1...2 {
            let app = launch(["-shot", "lab-breed-one"])
            let s = el(app, "lab.breed.shelf.3"), tray = el(app, "lab.breed.tray")
            guard s.exists, tray.exists else { say("CNC", A, "\(name): missing"); continue }
            let c = s.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5))
            let fresh = snap("stuck-\(name)-\(run)-0")
            c.press(forDuration: hold, thenDragTo: c.withOffset(d), withVelocity: v, thenHoldForDuration: 0)
            sleep(2)
            let drop = snap("stuck-\(name)-\(run)-1-drop")
            var notes: [String] = [], bug = false
            if el(app, "lab.profile.close").exists { notes.append("profile opened by the drag"); fingerTap(app, el(app, "lab.profile.close")); sleep(1) }
            if el(app, "lab.breed.shelf.3").label.contains("on the tray") { notes.append("#3 landed on tray anyway") }
            // a tap on another strain opens its profile
            fingerTap(app, el(app, "lab.breed.shelf.5")); sleep(2)
            let prof = el(app, "lab.profile.close").exists
            notes.append("tap #5 -> profile \(prof ? "opened" : "NOT opened")"); if !prof { bug = true }
            if prof { fingerTap(app, el(app, "lab.profile.close")); sleep(1) }
            // a second drag still lands
            if !el(app, "lab.breed.shelf.3").label.contains("on the tray") {
                el(app, "lab.breed.shelf.3").coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5))
                    .press(forDuration: 0.6, thenDragTo: tray.coordinate(withNormalizedOffset: CGVector(dx: 0.7, dy: 0.5)), withVelocity: .slow, thenHoldForDuration: 0.2)
                sleep(2)
                let ok = el(app, "lab.breed.shelf.3").label.contains("on the tray")
                notes.append("second drag \(ok ? "landed" : "did NOT land")"); if !ok { bug = true }
            }
            say(bug ? "BUG" : "OK", A, "\(name) run \(run): " + notes.joined(separator: ", ") + " [\(fresh) | \(drop) | \(snap("stuck-\(name)-\(run)-2-end"))]")
        } }
    }
}
