import XCTest

/// W1081 scratch touch driver: drives the installed Fungi Forage (sound off), turns and looks by closed-loop drags
/// (heading/pitch read back from the world line), writes stills and live fps/memory samples. Not part of the game.
final class Drive: XCTestCase {
    let bid = "com.thundergrouse.fungiforage"
    var env: [String: String] { ProcessInfo.processInfo.environment }
    var out: String { env["DRV_OUT"] ?? NSTemporaryDirectory() }
    var tag: String { env["DRV_TAG"] ?? "x" }
    override func setUp() { continueAfterFailure = true }

    func say(_ s: String) { print("DRV|\(tag)|\(s)") }
    func snap(_ name: String) {
        try? XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: "\(out)/\(tag)_\(name).png"))
    }
    func line(_ app: XCUIApplication) -> String { (app.otherElements["world"].value as? String) ?? "" }
    func num(_ key: String, _ s: String) -> Double? {
        guard let r = s.range(of: "\(key) (-?[0-9.]+)", options: .regularExpression) else { return nil }
        return Double(s[r].split(separator: " ").last!)
    }
    func numBefore(_ key: String, _ s: String) -> Double? {
        guard let r = s.range(of: "(-?[0-9.]+) \(key)", options: .regularExpression) else { return nil }
        return Double(s[r].split(separator: " ").first!)
    }
    func launch(_ view: Int) -> XCUIApplication {
        let app = XCUIApplication(bundleIdentifier: bid)
        app.terminate()
        app.launchArguments = ["-silent", "-soundOff", "-freshSave", "-fourForests", "-stand", "D1S1", "-view", "\(view)"]
        app.launch()
        let w = app.otherElements["world"]
        XCTAssertTrue(w.waitForExistence(timeout: 120))
        let deadline = Date() + 120
        while Date() < deadline, !line(app).contains("baked x") { sleep(1) }
        sleep(6)
        say("launched view \(view): \(line(app).replacingOccurrences(of: "\n", with: " / ").prefix(400))")
        return app
    }
    /// Drag until heading and pitch are within 0.02 rad of the target.
    func aim(_ app: XCUIApplication, heading th: Double?, pitch tp: Double) {
        var startY = 0.5
        for attempt in 0..<10 {
            sleep(2)   // the shown pose refreshes once a second
            let l = line(app)
            guard let h = num("heading", l), let p = num("pitch", l), let fov = num("fov", l) else { say("no pose: \(l)"); return }
            var dh = (th ?? h) - h
            while dh > .pi { dh -= 2 * .pi }; while dh < -.pi { dh += 2 * .pi }
            let dp = tp - p
            if abs(dh) < 0.02 && abs(dp) < 0.02 { say("aimed heading \(h) pitch \(p) after \(attempt) drags"); return }
            let k = 0.003 * fov / 60
            var dx = dh / k, dy = dp / k
            dx = max(-300, min(300, dx)); dy = max(-560, min(560, dy))
            let size = app.frame.size
            let sx = 0.5 - dx / 2 / size.width, sy = startY - dy / 2 / size.height
            let from = app.coordinate(withNormalizedOffset: CGVector(dx: sx, dy: sy))
            from.press(forDuration: 0.05, thenDragTo: from.withOffset(CGVector(dx: dx, dy: dy)), withVelocity: 400, thenHoldForDuration: 0.4)
            startY = startY == 0.5 ? 0.45 : 0.5
        }
        let l = line(app); say("aim gave up at heading \(num("heading", l) ?? -9) pitch \(num("pitch", l) ?? -9)")
    }
    func sample(_ app: XCUIApplication, _ what: String, _ n: Int = 10) {
        var f: [Double] = [], m: [Double] = []
        for _ in 0..<n { sleep(1); let l = line(app); if let a = numBefore("fps", l) { f.append(a) }; if let b = num("mem", l) { m.append(b) } }
        let l = line(app)
        say("SAMPLE \(what) heading \(num("heading", l) ?? -9) pitch \(num("pitch", l) ?? -9) fps \(f.map { String(format: "%.1f", $0) }.joined(separator: ",")) mem \(m.map { String(format: "%.0f", $0) }.joined(separator: ","))")
    }

    @MainActor func testStills() {
        let app = launch(1)
        let h0 = num("heading", line(app)) ?? 0, p0 = num("pitch", line(app)) ?? -0.25
        say("open heading \(h0) pitch \(p0)")
        snap("v2_turn0")
        aim(app, heading: h0 - 2 * .pi / 3, pitch: p0); sleep(3); snap("v2_turn2")
        aim(app, heading: h0 - 4 * .pi / 3, pitch: p0); sleep(3); snap("v2_turn4")
        aim(app, heading: h0, pitch: 1.15); sleep(4); snap("v2_up")
        app.terminate()
    }

    @MainActor func testPerfUp() {
        for rep in 1...2 {
            for v in 0...2 {
                let app = launch(v)
                sample(app, "rep\(rep) stand\(v + 1) standing")
                aim(app, heading: nil, pitch: 1.15)
                sleep(2)
                sample(app, "rep\(rep) stand\(v + 1) up")
                if rep == 1 { snap("perf_stand\(v + 1)_up") }
                app.terminate(); sleep(2)
            }
        }
    }

    // ---- W1086 (scratch): plan-driven stills. Plan file lines:  L view|find k  |  T name turns pitchDelta  |  A name heading pitch fov  |  S name
    func findXY(_ s: String) -> (Double, Double)? {
        guard let r = s.range(of: "find (-?[0-9.]+),(-?[0-9.]+)", options: .regularExpression) else { return nil }
        let p = s[r].dropFirst(5).split(separator: ","); return (Double(p[0]) ?? 0.5, Double(p[1]) ?? 0.5)
    }
    func launchArgs(_ extra: [String]) -> XCUIApplication {
        let app = XCUIApplication(bundleIdentifier: bid)
        app.terminate()
        app.launchArguments = ["-silent", "-soundOff", "-freshSave", "-fourForests", "-stand", "D1S1"] + extra
        app.launch()
        let w = app.otherElements["world"]
        XCTAssertTrue(w.waitForExistence(timeout: 120))
        let deadline = Date() + 120
        while Date() < deadline, !line(app).contains("baked x") { sleep(1) }
        sleep(6)
        say("launched \(extra): \(line(app).replacingOccurrences(of: "\n", with: " / ").prefix(400))")
        return app
    }
    /// Zoom IN only, in damped steps (a zoom-out pinch starts at the screen corners and can press a button). Never pinches out.
    func zoom(_ app: XCUIApplication, to t: Double) {
        var seen: [Double] = []
        for _ in 0..<12 {
            sleep(2)
            guard let f = num("fov", line(app)) else { say("no fov"); return }
            seen.append(f)
            if f <= t + 0.6 { break }
            let s = max(1.05, 1 + (f / t - 1) * 0.45)
            app.pinch(withScale: CGFloat(s), velocity: 1.0)
        }
        say("zoom want \(t): fov steps \(seen)")
    }
    /// In a find's close view: one-axis drags that start away from the mushroom, so the drag looks round and never pulls it.
    func aimClose(_ app: XCUIApplication, heading th: Double, pitch tp: Double) {
        for attempt in 0..<18 {
            sleep(2)
            let l = line(app)
            guard let h = num("heading", l), let p = num("pitch", l), let fov = num("fov", l) else { say("no pose: \(l)"); return }
            var dh = th - h
            while dh > .pi { dh -= 2 * .pi }; while dh < -.pi { dh += 2 * .pi }
            let dp = tp - p
            if abs(dh) < 0.02 && abs(dp) < 0.02 { say("aimed(close) heading \(h) pitch \(p) after \(attempt) drags"); return }
            let k = 0.003 * fov / 60
            let size = app.frame.size
            let f = findXY(l) ?? (0.5, 0.5)
            if abs(dh) >= 0.02 {
                let dx = max(-280, min(280, dh / k))
                let y = f.1 > 0.45 ? 0.17 : 0.83
                let from = app.coordinate(withNormalizedOffset: CGVector(dx: 0.5 - dx / 2 / size.width, dy: y))
                from.press(forDuration: 0.05, thenDragTo: from.withOffset(CGVector(dx: dx, dy: 0)), withVelocity: 400, thenHoldForDuration: 0.4)
            } else {
                let dy = max(-480, min(480, dp / k))
                let x = f.0 > 0.5 ? 0.07 : 0.93
                let from = app.coordinate(withNormalizedOffset: CGVector(dx: x, dy: 0.5 - dy / 2 / size.height))
                from.press(forDuration: 0.05, thenDragTo: from.withOffset(CGVector(dx: 0, dy: dy)), withVelocity: 400, thenHoldForDuration: 0.4)
            }
        }
        let l = line(app); say("aim(close) gave up at heading \(num("heading", l) ?? -9) pitch \(num("pitch", l) ?? -9)")
    }
    func shot(_ app: XCUIApplication, _ name: String) {
        sleep(3); snap(name)
        say("SHOT \(name): \(line(app).replacingOccurrences(of: "\n", with: " / "))")
    }

    @MainActor func testPlan() {
        guard let path = env["DRV_PLAN"], let text = try? String(contentsOfFile: path, encoding: .utf8) else { XCTFail("no plan"); return }
        var app: XCUIApplication? = nil
        var h0 = 0.0, p0 = -0.25, close = false
        for raw in text.split(separator: "\n") {
            let w = raw.split(separator: " ").map(String.init)
            guard let c = w.first, !c.hasPrefix("#") else { continue }
            if c == "L", w.count >= 3 {
                app?.terminate(); sleep(2)
                close = w[1] == "find"
                let a = launchArgs(["-" + w[1], w[2]]); app = a
                h0 = num("heading", line(a)) ?? 0; p0 = num("pitch", line(a)) ?? -0.25
                say("open \(w[1]) \(w[2]) heading \(h0) pitch \(p0)")
            } else if let a = app, c == "T", w.count >= 4 {
                aim(a, heading: h0 - (Double(w[2]) ?? 0) * .pi / 3, pitch: p0 + (Double(w[3]) ?? 0)); shot(a, w[1])
            } else if let a = app, c == "A", w.count >= 5 {
                let h = Double(w[2]) ?? 0, p = Double(w[3]) ?? 0, f = Double(w[4]) ?? 60
                if close { aimClose(a, heading: h, pitch: p) } else { zoom(a, to: f); aim(a, heading: h, pitch: p) }
                shot(a, w[1])
            } else if let a = app, c == "S", w.count >= 2 {
                shot(a, w[1])
            }
        }
        app?.terminate()
    }
}
