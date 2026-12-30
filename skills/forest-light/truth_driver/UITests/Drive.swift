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
}
