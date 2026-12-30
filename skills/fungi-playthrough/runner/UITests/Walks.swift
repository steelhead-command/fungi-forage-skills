import XCTest

/// Playthrough walks (W93; first written for the W237 hunt on the mini, 15 Nov). Drives the installed FungiV5 by bundle id, sound off (-silent -soundOff).
/// Prints "PT|<walk>|<what>|<numbers line>" and writes stills to PT_OUT.
final class Walks: XCTestCase {
    let bid = "com.thundergrouse.fungifriends"
    var out: String { ProcessInfo.processInfo.environment["PT_OUT"] ?? NSTemporaryDirectory() }
    override func setUp() { continueAfterFailure = true }

    func v(_ e: XCUIElement) -> String { (e.value as? String) ?? "" }
    func say(_ walk: String, _ what: String, _ line: String = "") { print("PT|\(walk)|\(what)|\(line.prefix(700))") }
    func snap(_ name: String) {
        let p = "\(out)/\(ProcessInfo.processInfo.environment["PT_PREFIX"] ?? "")\(name).png"
        try? XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: p))
    }
    @discardableResult
    func waitFor(_ e: XCUIElement, _ s: String, _ seconds: Double = 30) -> Bool {
        let deadline = Date() + seconds
        while Date() < deadline { if e.exists, v(e).contains(s) { return true }; usleep(300_000) }
        return e.exists && v(e).contains(s)
    }
    func launch(_ args: [String], fresh: Bool = true) -> XCUIApplication {
        let app = XCUIApplication(bundleIdentifier: bid)
        app.terminate()
        let extra = (ProcessInfo.processInfo.environment["PT_EXTRA"] ?? "").split(separator: " ").map(String.init)
        app.launchArguments = ["-silent", "-soundOff"] + (fresh ? ["-freshSave"] : []) + args + extra
        app.launch()
        return app
    }
    func point(_ key: String, in s: String) -> CGVector? {
        guard let r = s.range(of: key + " ") else { return nil }
        let rest = s[r.upperBound...].split(whereSeparator: { $0 == " " || $0 == "\n" }).first.map(String.init) ?? ""
        let xy = rest.split(separator: ",").compactMap { Double($0.trimmingCharacters(in: CharacterSet(charactersIn: "|"))) }
        return xy.count >= 2 ? CGVector(dx: xy[0], dy: xy[1]) : nil
    }
    func where_(_ app: XCUIApplication) -> String {
        let h = app.otherElements["home"], m = app.otherElements["map"], w = app.otherElements["world"], l = app.otherElements["lab"], g = app.otherElements["grow"]
        if l.exists { return "lab: " + v(l) }
        if g.exists { return "grow: " + v(g) }
        if h.exists { return "home: " + v(h) }
        if m.exists { return "map: " + v(m) }
        if w.exists { return "forest: " + v(w) }
        return "none (state \(app.state.rawValue))"
    }
    func tapChip(_ app: XCUIApplication, _ id: String) {
        let b = app.buttons["home_\(id)"]
        if b.waitForExistence(timeout: 5) { b.tap() } else { say("chip", "MISSING home_\(id)") }
    }

    // MARK: 1. travel round, cottage map after forest and after yard (B12)
    @MainActor func testA_TravelAndMapAfterYard() {
        let app = launch(["-demo", "-debug"])
        let home = app.otherElements["home"], map = app.otherElements["map"], world = app.otherElements["world"]
        XCTAssertTrue(home.waitForExistence(timeout: 40))
        waitFor(home, "station map_table", 40); sleep(8)
        say("A", "cottage start", v(home)); snap("01_cottage_maptable_start")
        app.buttons["openTableMap"].tap()
        waitFor(map, "baked x", 30); sleep(2)
        say("A", "map first", v(map)); snap("02_map_first")
        app.buttons["pin_D1"].tap(); sleep(1)
        app.buttons["stand_D1S1"].tap()
        waitFor(world, "baked x", 90); sleep(3)
        say("A", "forest D1S1", v(world)); snap("03_forest_D1S1")
        app.buttons["leaveForest"].tap()
        waitFor(map, "baked x", 30); sleep(3)
        say("A", "map after forest", v(map)); snap("04_map_after_forest")
        app.buttons["goHome"].tap()
        waitFor(home, "station map_table", 20); sleep(3)
        say("A", "cottage after forest", v(home)); snap("05_cottage_table_after_forest")
        tapChip(app, "door_out"); sleep(2)
        app.buttons["goYard"].tap()
        waitFor(home, "yard |", 40); waitFor(home, "station room", 10); sleep(3)
        say("A", "yard", v(home)); snap("06_yard_birdseye")
        tapChip(app, "door_in"); sleep(2)
        app.buttons["goCottage"].tap()
        waitFor(home, "cottage |", 30); sleep(3)
        say("A", "cottage after yard", v(home)); snap("07_cottage_door_after_yard")
        tapChip(app, "map_table"); sleep(3)
        say("A", "cottage map table after yard", v(home)); snap("08_cottage_table_after_yard")
        app.buttons["openTableMap"].tap()
        waitFor(map, "baked x", 30); sleep(3)
        say("A", "map after yard", v(map)); snap("09_map_after_yard")
        // a second round: yard twice, the lab in between
        app.buttons["goHome"].tap(); waitFor(home, "station map_table", 20); sleep(2)
        tapChip(app, "door_out"); sleep(2); app.buttons["goYard"].tap(); waitFor(home, "yard |", 30); sleep(3)
        app.buttons["home_lab"].tap()
        let lab = app.otherElements["lab"]
        _ = lab.waitForExistence(timeout: 30); sleep(4)
        say("A", "lab from yard", where_(app)); snap("10_lab_from_yard")
        if app.buttons["leaveLab"].waitForExistence(timeout: 5) { app.buttons["leaveLab"].tap() } else { say("A", "NO leaveLab button") }
        sleep(5)
        say("A", "after leave lab", where_(app)); snap("11_after_leave_lab")
        if home.exists, !v(home).hasPrefix("cottage") { tapChip(app, "door_in"); sleep(2); app.buttons["goCottage"].tap(); sleep(4) }
        if home.exists { tapChip(app, "map_table"); sleep(3); snap("12_cottage_table_after_lab_yard"); say("A", "cottage table after lab+yard", v(home))
            app.buttons["openTableMap"].tap(); waitFor(map, "baked x", 30); sleep(3) }
        say("A", "map after lab+yard", where_(app)); snap("13_map_after_lab_yard")
        // forest again then map
        if app.buttons["pin_D2"].waitForExistence(timeout: 5) {
            app.buttons["pin_D2"].tap(); sleep(1)
            let s = app.buttons.matching(NSPredicate(format: "identifier BEGINSWITH 'stand_D2'")).firstMatch
            if s.waitForExistence(timeout: 5) { s.tap(); waitFor(world, "baked x", 90); sleep(3); snap("14_forest_D2"); say("A", "forest D2", v(world))
                app.buttons["leaveForest"].tap(); waitFor(map, "baked x", 30); sleep(3); snap("15_map_after_D2"); say("A", "map after D2", where_(app)) }
            else { say("A", "D2 stand locked or missing", where_(app)); snap("14_map_D2_sheet") }
        }
        say("A", "end", where_(app))
        app.terminate()
    }

    // MARK: 2. taps during glides
    @MainActor func testB_TapsDuringGlides() {
        let app = launch(["-demo", "-debug", "-allFinds", "-homeTest", "-coins", "5000"])
        let home = app.otherElements["home"], map = app.otherElements["map"], world = app.otherElements["world"]
        XCTAssertTrue(home.waitForExistence(timeout: 40)); waitFor(home, "station map_table", 40); sleep(8)
        // cottage: shelves then door_out inside the 1.4 s glide
        app.buttons["home_shelves"].tap(); app.buttons["home_door_out"].tap()
        sleep(3); say("B", "cottage shelves->door_out in glide", v(home)); snap("20_glide_cottage_two_chips")
        // map table opening glide, then shelves chip and goYard inside the glide
        tapChip(app, "map_table"); sleep(3)
        app.buttons["openTableMap"].tap()
        if app.buttons["home_shelves"].exists { app.buttons["home_shelves"].tap() }
        sleep(4); say("B", "openTableMap then shelves in glide", where_(app)); snap("21_glide_map_open_then_shelves")
        if map.exists { app.buttons["goHome"].tap(); sleep(3) }
        // door: goYard then goCottage at once
        tapChip(app, "door_out"); sleep(2)
        app.buttons["goYard"].tap()
        if app.buttons["goCottage"].exists { app.buttons["goCottage"].tap() }
        sleep(5); say("B", "goYard then goCottage", where_(app)); snap("22_goYard_goCottage")
        if !v(home).hasPrefix("yard") { tapChip(app, "door_out"); sleep(2); app.buttons["goYard"].tap() }
        waitFor(home, "yard |", 40); waitFor(home, "station room", 10); sleep(3)
        // yard: area tap then another area inside the glide
        let line = v(home)
        if let a = point("area farm_stand", in: line), let b = point("area storage_basket", in: line) {
            app.coordinate(withNormalizedOffset: a).tap(); usleep(300_000); app.coordinate(withNormalizedOffset: b).tap()
            sleep(3); say("B", "yard area->area in glide", v(home)); snap("23_glide_yard_two_areas")
        } else { say("B", "no area points", line) }
        // Lab chip inside a glide (W225 says nothing)
        app.buttons["home_bed_logs"].tap(); app.buttons["home_lab"].tap()
        sleep(4); say("B", "beds then Lab in glide", where_(app)); snap("24_glide_beds_then_lab")
        if app.otherElements["lab"].exists { app.buttons["leaveLab"].tap(); sleep(5) }
        // basket: pop then Back inside the rise
        if home.exists {
            tapChip(app, "storage_basket"); sleep(3)
            if let p = point("station storage_basket", in: v(home)) {
                app.coordinate(withNormalizedOffset: p).tap(); usleep(150_000)
                if app.buttons["homeBack"].exists { app.buttons["homeBack"].tap() }
                sleep(3); say("B", "basket pop then Back in rise", v(home)); snap("25_basket_pop_back_in_rise")
                tapChip(app, "storage_basket"); sleep(3)
                if let p2 = point("station storage_basket", in: v(home)) { app.coordinate(withNormalizedOffset: p2).tap(); sleep(2) }
                say("B", "basket pop again", v(home)); snap("26_basket_pop_again")
                // pick a mushroom then tap a chip at once
                if let s = v(home).range(of: "shroom ") {
                    let id = v(home)[s.upperBound...].split(separator: " ").first.map(String.init) ?? ""
                    if let sp = point("shroom \(id)", in: v(home)) { app.coordinate(withNormalizedOffset: sp).tap(); usleep(200_000) }
                    app.buttons["home_farm_stand"].tap()
                    sleep(3); say("B", "held then farm_stand chip", v(home)); snap("27_held_then_chip")
                }
            }
        }
        // map: stand glide then pin of another drop-in
        if home.exists {
            if !v(home).hasPrefix("cottage") { tapChip(app, "door_in"); sleep(2); app.buttons["goCottage"].tap(); sleep(4) }
            tapChip(app, "map_table"); sleep(3); app.buttons["openTableMap"].tap(); waitFor(map, "baked x", 30); sleep(2)
        }
        if map.exists {
            app.buttons["pin_D1"].tap(); sleep(1)
            let d2 = app.buttons["pin_D2"]
            app.buttons["stand_D1S1"].tap()
            if d2.exists { d2.tap() }
            sleep(1); say("B", "stand then pin_D2 in walk-in", where_(app)); snap("28_walkin_then_other_pin")
            waitFor(world, "baked x", 60); sleep(2)
            // leave twice fast
            if app.buttons["leaveForest"].exists { app.buttons["leaveForest"].tap(); if app.buttons["leaveForest"].exists { app.buttons["leaveForest"].tap() } }
            sleep(5); say("B", "leave forest twice", where_(app)); snap("29_leave_twice")
        }
        say("B", "end", where_(app))
        app.terminate()
    }

    // MARK: 3. relaunch mid-step
    @MainActor func testC_RelaunchMidStep() {
        // a: a mushroom held from the popped basket
        var app = launch(["-allFinds", "-homeTest", "-yard"])
        var home = app.otherElements["home"]
        waitFor(home, "station room", 60); sleep(3)
        if let p = point("area storage_basket", in: v(home)) { app.coordinate(withNormalizedOffset: p).tap() }
        waitFor(home, "station storage_basket", 5); sleep(2)
        if let p = point("station storage_basket", in: v(home)) { app.coordinate(withNormalizedOffset: p).tap() }
        waitFor(home, "popped yes", 5); sleep(1)
        if let s = v(home).range(of: "shroom ") {
            let id = v(home)[s.upperBound...].split(separator: " ").first.map(String.init) ?? ""
            if let sp = point("shroom \(id)", in: v(home)) { app.coordinate(withNormalizedOffset: sp).tap() }
        }
        sleep(1); say("C", "held before relaunch", v(home)); snap("30_held_before_relaunch")
        app.terminate()
        app = launch(["-yard"], fresh: false); home = app.otherElements["home"]
        waitFor(home, "station room", 60); sleep(3)
        say("C", "after relaunch (held)", v(home)); snap("31_after_relaunch_held")
        // b: send one to the stall then relaunch
        if let p = point("area storage_basket", in: v(home)) { app.coordinate(withNormalizedOffset: p).tap(); sleep(2) }
        if let p = point("station storage_basket", in: v(home)) { app.coordinate(withNormalizedOffset: p).tap(); sleep(2) }
        if let s = v(home).range(of: "shroom ") {
            let id = v(home)[s.upperBound...].split(separator: " ").first.map(String.init) ?? ""
            if let sp = point("shroom \(id)", in: v(home)) { app.coordinate(withNormalizedOffset: sp).tap(); sleep(1) }
            if app.buttons["heldStall"].waitForExistence(timeout: 3) { app.buttons["heldStall"].tap(); sleep(1) }
        }
        say("C", "after one to stall", v(home)); snap("32_one_to_stall")
        app.terminate()
        app = launch(["-yard"], fresh: false); home = app.otherElements["home"]
        waitFor(home, "station room", 60); sleep(3)
        say("C", "after relaunch (stall)", v(home)); snap("33_after_relaunch_stall")
        app.terminate()

        // c: decoration placed then relaunch mid-selection
        app = launch(["-yard", "-coins", "500", "-homeDecorate"]); home = app.otherElements["home"]
        waitFor(home, "station room", 60)
        let fern = app.descendants(matching: .any)["yard_fern"]
        if fern.waitForExistence(timeout: 10) {
            sleep(2); fern.tap(); sleep(1)
            app.coordinate(withNormalizedOffset: CGVector(dx: 0.45, dy: 0.40)).tap(); sleep(1)
            fern.tap(); sleep(1)
            app.coordinate(withNormalizedOffset: CGVector(dx: 0.30, dy: 0.55)).tap(); sleep(1)
            say("C", "two ferns placed", v(home) + " coins " + app.descendants(matching: .any)["homeCoins"].label); snap("34_decor_two_placed")
            fern.tap(); sleep(1)   // a card picked, not placed
        } else { say("C", "no fern card", v(home)) }
        app.terminate()
        app = launch(["-yard"], fresh: false); home = app.otherElements["home"]
        waitFor(home, "station room", 60); sleep(3)
        say("C", "after relaunch (decor)", v(home) + " coins " + app.descendants(matching: .any)["homeCoins"].label); snap("35_after_relaunch_decor")
        app.terminate()

        // d: log bed, holes drilled, relaunch
        app = launch(["-yard", "-logBedTest"]); home = app.otherElements["home"]
        waitFor(home, "station room", 60); sleep(2)
        if waitFor(home, "| holes 0", 15) {
            say("C", "log bed start", v(home)); snap("36_logbed_start")
        } else { say("C", "log bed no holes field", v(home)); snap("36_logbed_start") }
        app.terminate()
        app = launch(["-yard"], fresh: false); home = app.otherElements["home"]
        waitFor(home, "station room", 60); sleep(2)
        tapChip(app, "bed_logs"); waitFor(home, "station garden", 10); sleep(2)
        if let p = point("bed bed_logs", in: v(home)) { app.coordinate(withNormalizedOffset: p).tap(); waitFor(home, "station bed_logs", 10); sleep(3) }
        say("C", "log bed after relaunch", v(home)); snap("37_logbed_after_relaunch")
        app.terminate()

        // e: in a forest at a find's close view, relaunch
        app = launch(["-demo", "-stand", "D1S1", "-find", "1"])
        let world = app.otherElements["world"]
        waitFor(world, "baked x", 90); sleep(3)
        say("C", "forest at find 1", v(world)); snap("38_forest_find_before_relaunch")
        app.terminate()
        app = launch(["-demo"], fresh: false)
        sleep(15)
        say("C", "after relaunch (forest)", where_(app)); snap("39_after_relaunch_forest")
        if app.buttons["leaveForest"].waitForExistence(timeout: 30) { app.buttons["leaveForest"].tap(); sleep(6); say("C", "leave after relaunch", where_(app)); snap("40_leave_after_relaunch") }
        app.terminate()

        // f: in the lab, relaunch (the save does not keep "in the lab")
        app = launch(["-lab", "-labTest"])
        sleep(15); say("C", "lab", where_(app)); snap("41_lab_before_relaunch")
        app.terminate()
        app = launch([], fresh: false); sleep(15)
        say("C", "after relaunch (lab)", where_(app)); snap("42_after_relaunch_lab")
        app.terminate()

        // g: the outbuilding, relaunch
        app = launch(["-growTest", "-grow"])
        sleep(20); say("C", "grow", where_(app)); snap("43_grow_before_relaunch")
        app.terminate()
        app = launch(["-grow"], fresh: false); sleep(20)
        say("C", "after relaunch (grow)", where_(app)); snap("44_after_relaunch_grow")
        app.terminate()
    }

    func drag(_ app: XCUIApplication, _ a: CGVector, _ b: CGVector) {
        app.coordinate(withNormalizedOffset: a).press(forDuration: 0.3, thenDragTo: app.coordinate(withNormalizedOffset: b))
    }
    func pt(_ key: String, _ s: String) -> CGVector? { point(" " + key, in: " " + s) }
    func ints(_ s: String, _ re: String) -> [Int] {
        guard let r = try? NSRegularExpression(pattern: re) else { return [] }
        return r.matches(in: s, range: NSRange(s.startIndex..., in: s)).compactMap { m in Range(m.range(at: 1), in: s).flatMap { Int(s[$0]) } }
    }

    // MARK: 4. log bed drill and plugs, relaunch mid-step
    @MainActor func testD_LogBedRelaunch() {
        var app = launch(["-yard", "-logBedTest"])
        var home = app.otherElements["home"]
        waitFor(home, "station room", 60); sleep(2)
        tapChip(app, "bed_logs"); waitFor(home, "station garden", 10); sleep(2)
        if let p = pt("bed bed_logs", v(home)) { app.coordinate(withNormalizedOffset: p).tap() }
        waitFor(home, "station bed_logs", 10); sleep(3)
        say("D", "log bed close", v(home)); snap("50_logbed_close")
        for i in 0..<4 { if let a = pt("drill", v(home)), let b = pt("log", v(home)) { drag(app, a, b); waitFor(home, "| holes \(i + 1)", 5) } }
        for k in 0..<2 { if let a = pt("dish", v(home)), let b = pt("hole \(k)", v(home)) { drag(app, a, b); waitFor(home, "| plugs \(k + 1)", 5) } }
        sleep(1); say("D", "4 holes 2 plugs", v(home)); snap("51_logbed_4holes_2plugs")
        // a drill drag during the glide in (fresh tap on the bed)
        app.terminate()
        app = launch(["-yard"], fresh: false); home = app.otherElements["home"]
        waitFor(home, "station room", 60); sleep(2)
        tapChip(app, "bed_logs"); waitFor(home, "station garden", 10); sleep(2)
        if let p = pt("bed bed_logs", v(home)) { app.coordinate(withNormalizedOffset: p).tap() }
        waitFor(home, "station bed_logs", 10); sleep(3)
        say("D", "after relaunch", v(home)); snap("52_logbed_after_relaunch")
        // drill during the glide: back to garden, tap bed, drag at once
        app.buttons["homeBack"].tap(); waitFor(home, "station garden", 10); sleep(2)
        if let p = pt("bed bed_logs", v(home)) { app.coordinate(withNormalizedOffset: p).tap(); usleep(300_000)
            if let a = pt("drill", v(home)), let b = pt("log", v(home)) { drag(app, a, b) } else { app.coordinate(withNormalizedOffset: CGVector(dx: 0.85, dy: 0.32)).press(forDuration: 0.3, thenDragTo: app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.33))) } }
        sleep(3); say("D", "drag during glide in", v(home)); snap("53_logbed_drag_in_glide")
        // inoculate by the paper button then relaunch
        let dish = app.buttons.matching(NSPredicate(format: "label BEGINSWITH 'Dish ' OR label CONTAINS[c] 'oyster'")).firstMatch
        if dish.waitForExistence(timeout: 5) { dish.tap(); sleep(2); say("D", "inoculated", v(home)); snap("54_logbed_inoculated") } else { say("D", "no dish button", v(home)) }
        app.terminate()
        app = launch(["-yard"], fresh: false); home = app.otherElements["home"]
        waitFor(home, "station room", 60); sleep(2)
        tapChip(app, "bed_logs"); waitFor(home, "station garden", 10); sleep(2)
        if let p = pt("bed bed_logs", v(home)) { app.coordinate(withNormalizedOffset: p).tap() }
        waitFor(home, "station bed_logs", 10); sleep(3)
        say("D", "inoculated after relaunch", v(home)); snap("55_logbed_inoculated_after_relaunch")
        app.terminate()
    }

    // MARK: 5. grow rooms, both switch settings, relaunch mid-cart
    func growWalk(_ new: Bool, _ tag: String) {
        var app = launch(["-growTest", "-grow"] + (new ? ["-newGrowRooms"] : []))
        var grow = app.otherElements["grow"]
        _ = grow.waitForExistence(timeout: 60)
        waitFor(grow, new ? "rooms new" : "rooms today", new ? 120 : 15); sleep(new ? 8 : 3)
        say("E\(tag)", "incubation", v(grow)); snap("60\(tag)_grow_incubation")
        let s0 = v(grow)
        if let r = s0.range(of: "| bag ") {
            let key = "bag " + (s0[r.upperBound...].split(separator: " ").first ?? "")
            if let p = point(key, in: s0) { app.coordinate(withNormalizedOffset: p).tap() }
        }
        waitFor(grow, "cart out", 5); sleep(2)
        let s1 = v(grow)
        if let c = point("cart", in: s1), let d = point("door", in: s1) {
            // half a push, then let go
            let mid = CGVector(dx: (c.dx + d.dx) / 2, dy: (c.dy + d.dy) / 2)
            app.coordinate(withNormalizedOffset: c).press(forDuration: 0.2, thenDragTo: app.coordinate(withNormalizedOffset: mid), withVelocity: 250, thenHoldForDuration: 0.3)
            sleep(1); say("E\(tag)", "half push", v(grow)); snap("61\(tag)_grow_half_push")
        } else { say("E\(tag)", "no cart point", s1) }
        app.terminate()
        app = launch(["-grow"] + (new ? ["-newGrowRooms"] : []), fresh: false); grow = app.otherElements["grow"]
        _ = grow.waitForExistence(timeout: 60); waitFor(grow, new ? "rooms new" : "rooms today", new ? 120 : 15); sleep(new ? 8 : 3)
        say("E\(tag)", "after relaunch mid-cart", v(grow)); snap("62\(tag)_grow_after_relaunch")
        // full push now and fruiting room; leave the outbuilding and look at the yard and map
        let s2 = v(grow)
        if let r = s2.range(of: "| bag ") {
            let key = "bag " + (s2[r.upperBound...].split(separator: " ").first ?? "")
            if let p = point(key, in: s2) { app.coordinate(withNormalizedOffset: p).tap(); waitFor(grow, "cart out", 5); sleep(2) }
        }
        if let c = point("cart", in: v(grow)), let d = point("door", in: v(grow)) {
            app.coordinate(withNormalizedOffset: c).press(forDuration: 0.2, thenDragTo: app.coordinate(withNormalizedOffset: d), withVelocity: 250, thenHoldForDuration: 0.3)
            // a tap on Leave during the room glide
            if app.buttons["leaveGrow"].exists { app.buttons["leaveGrow"].tap() }
            sleep(4); say("E\(tag)", "cart pushed then Leave in glide", where_(app)); snap("63\(tag)_cart_then_leave")
        }
        app.terminate()
    }
    @MainActor func testE_GrowRooms() { growWalk(false, "a"); growWalk(true, "b") }

    // MARK: 6. lab: a dish in hand, relaunch; fridge and freezer counts survive
    @MainActor func testF_LabRelaunch() {
        var app = launch(["-allFinds", "-labTest", "-coldTest", "-lab", "-labStation", "incubator"])
        var lab = app.otherElements["lab"]
        _ = lab.waitForExistence(timeout: 60); waitFor(lab, "station incubator", 60); sleep(3)
        if let h = pt("handle incubator", v(lab)) { app.coordinate(withNormalizedOffset: h).tap() }
        waitFor(lab, "incubator open", 3); sleep(2)
        let before = v(lab)
        let ids = ints(before, " dish(\\d+) ")
        say("F", "incubator open dishes \(ids)", before); snap("70_lab_incubator_open")
        if let id = ids.first, let p = pt("dish\(id)", before) { app.coordinate(withNormalizedOffset: p).tap(); sleep(1) }
        if app.buttons["station_fridge"].exists { app.buttons["station_fridge"].tap(); sleep(3) }
        say("F", "dish carried to fridge", v(lab)); snap("71_lab_dish_carried")
        app.terminate()
        app = launch([], fresh: false)
        let home = app.otherElements["home"]
        waitFor(home, "station map_table", 40); sleep(3)
        say("F", "relaunch opens", where_(app)); snap("72_relaunch_after_carry")
        app.buttons["home_lab"].tap()
        lab = app.otherElements["lab"]; _ = lab.waitForExistence(timeout: 30); sleep(5)
        if let t = pt("at incubator", v(lab)) { app.coordinate(withNormalizedOffset: t).tap(); waitFor(lab, "station incubator", 5); sleep(2) }
        if let h = pt("handle incubator", v(lab)) { app.coordinate(withNormalizedOffset: h).tap(); waitFor(lab, "incubator open", 3); sleep(2) }
        let after = v(lab)
        say("F", "incubator after relaunch dishes \(ints(after, " dish(\\d+) "))", after); snap("73_incubator_after_relaunch")
        if app.buttons["station_fridge"].exists { app.buttons["station_fridge"].tap(); waitFor(lab, "station fridge", 5); sleep(2) }
        if let h = pt("handle fridge", v(lab)) { app.coordinate(withNormalizedOffset: h).tap(); waitFor(lab, "fridge open", 3); sleep(2) }
        say("F", "fridge after relaunch", v(lab)); snap("74_fridge_after_relaunch")
        if app.buttons["station_freezer_80"].exists { app.buttons["station_freezer_80"].tap(); sleep(3) }
        if let h = pt("handle freezer_80", v(lab)) { app.coordinate(withNormalizedOffset: h).tap(); sleep(3) }
        say("F", "freezer after relaunch", v(lab)); snap("75_freezer_after_relaunch")
        app.buttons["leaveLab"].tap(); sleep(5)
        say("F", "leave lab", where_(app)); snap("76_after_leave_lab")
        app.terminate()
    }

    // MARK: 7. travel every pair, taps during glides in grow, lab and forest; the shop
    @MainActor func testG_TravelPairs() {
        let app = launch(["-demo", "-debug", "-growTest", "-labTest"])
        let home = app.otherElements["home"], map = app.otherElements["map"], world = app.otherElements["world"]
        let lab = app.otherElements["lab"], grow = app.otherElements["grow"]
        waitFor(home, "station map_table", 40); sleep(6)
        // cottage -> yard -> outbuilding
        tapChip(app, "door_out"); sleep(2); app.buttons["goYard"].tap(); waitFor(home, "yard |", 40); waitFor(home, "station room", 10); sleep(2)
        if let p = point("area outbuilding", in: v(home)) { app.coordinate(withNormalizedOffset: p).tap(); sleep(2) }
        if app.buttons["goGrow"].waitForExistence(timeout: 5) { app.buttons["goGrow"].tap() }
        _ = grow.waitForExistence(timeout: 30); sleep(4)
        say("G", "grow from yard", where_(app)); snap("80_grow_from_yard")
        // room chips in a glide
        let fr = app.buttons.matching(NSPredicate(format: "label == 'Fruiting'")).firstMatch
        let inc = app.buttons.matching(NSPredicate(format: "label == 'Incubation'")).firstMatch
        if fr.exists && inc.exists { fr.tap(); inc.tap(); sleep(3); say("G", "fruiting then incubation in glide", v(grow)); snap("81_grow_two_rooms_in_glide") }
        if fr.exists { fr.tap(); usleep(200_000); app.buttons["leaveGrow"].tap(); sleep(4); say("G", "fruiting then Leave in glide", where_(app)); snap("82_grow_leave_in_glide") }
        else { app.buttons["leaveGrow"].tap(); sleep(4) }
        // yard -> path to the lab
        if home.exists, !v(home).contains("station room") { if app.buttons["homeBack"].exists { app.buttons["homeBack"].tap(); sleep(2) } }
        if let p = point("area path_out", in: v(home)) { app.coordinate(withNormalizedOffset: p).tap(); sleep(3) }
        if !lab.exists, app.buttons["home_lab"].exists { say("G", "path_out did not open the lab", v(home)); snap("83a_path_out_no_lab"); app.buttons["home_lab"].tap() }
        _ = lab.waitForExistence(timeout: 30); sleep(4)
        say("G", "lab from yard path", where_(app)); snap("83_lab_from_path")
        // lab station chips in a glide, Leave in a glide
        let hood = app.buttons["station_flow_hood"], fridge = app.buttons["station_fridge"], dna = app.buttons["station_dna"]
        if hood.exists && fridge.exists { hood.tap(); fridge.tap(); sleep(3); say("G", "hood then fridge in glide", v(lab)); snap("84_lab_two_stations_in_glide") }
        if dna.exists { dna.tap(); usleep(200_000); app.buttons["leaveLab"].tap(); sleep(5); say("G", "dna then Leave in glide", where_(app)); snap("85_lab_leave_in_glide") }
        // back to the cottage and the map, a forest, view chips in a glide, Leave in a glide
        if home.exists, v(home).hasPrefix("yard") { tapChip(app, "door_in"); sleep(2); app.buttons["goCottage"].tap(); waitFor(home, "cottage |", 20); sleep(2) }
        if home.exists { tapChip(app, "map_table"); sleep(3); app.buttons["openTableMap"].tap(); waitFor(map, "baked x", 30); sleep(2) }
        say("G", "map", where_(app)); snap("86_map")
        if map.exists {
            app.buttons["pin_D1"].tap(); sleep(1); app.buttons["stand_D1S1"].tap(); waitFor(world, "baked x", 90); sleep(3)
            app.buttons["view1"].tap(); app.buttons["view2"].tap(); sleep(3); say("G", "view1 then view2 in glide", v(world)); snap("87_forest_two_views_in_glide")
            app.buttons["view0"].tap(); usleep(200_000); app.buttons["leaveForest"].tap(); sleep(6)
            say("G", "view then Leave in glide", where_(app)); snap("88_forest_leave_in_glide")
        }
        // map -> basket -> lab -> leave -> map -> Home
        if map.exists {
            app.buttons["openStorage"].firstMatch.tap(); sleep(1)
            if app.buttons["enterLab"].waitForExistence(timeout: 5) { app.buttons["enterLab"].tap(); _ = lab.waitForExistence(timeout: 30); sleep(3) }
            say("G", "lab from map basket", where_(app)); snap("89_lab_from_map_basket")
            if app.buttons["leaveLab"].exists { app.buttons["leaveLab"].tap(); sleep(5) }
            say("G", "leave lab to", where_(app)); snap("90_leave_lab_from_map_route")
            if map.exists { app.buttons["goHome"].tap(); sleep(4) }
            say("G", "home from map", where_(app)); snap("91_home_from_map")
        }
        app.terminate()
        // the shop page (in the Simulator it may be empty)
        let a2 = launch(["-labTest", "-labShow", "-lab", "-labStation", "dna"])
        sleep(15)
        if a2.buttons["openShop"].waitForExistence(timeout: 20) { a2.buttons["openShop"].tap(); sleep(6); say("G", "shop", where_(a2)); snap("92_shop") }
        else { say("G", "no openShop at DNA", where_(a2)); snap("92_no_gem_shop") }
        a2.terminate()
    }

    // MARK: 8. after an existing touch test left its save: relaunch (no -freshSave) and read the lab
    @MainActor func testH_LabAfterRelaunch() {
        let app = launch([], fresh: false)
        let home = app.otherElements["home"], lab = app.otherElements["lab"]
        sleep(12)
        say("H", "relaunch opens", where_(app)); snap("relaunch_opens")
        if !lab.exists {
            if home.exists, app.buttons["home_lab"].waitForExistence(timeout: 10) { app.buttons["home_lab"].tap() }
            else if app.buttons["openStorage"].exists { app.buttons["openStorage"].firstMatch.tap(); if app.buttons["enterLab"].waitForExistence(timeout: 5) { app.buttons["enterLab"].tap() } }
        }
        _ = lab.waitForExistence(timeout: 30); sleep(5)
        say("H", "lab", v(lab)); snap("lab")
        for st in ["incubator", "fridge", "dna", "flow_hood"] {
            let b = app.buttons["station_\(st)"]
            if b.waitForExistence(timeout: 3) { b.tap(); waitFor(lab, "station \(st)", 5); sleep(2) }
            if let h = pt("handle \(st)", v(lab)) { app.coordinate(withNormalizedOffset: h).tap(); sleep(2) }
            say("H", st, v(lab)); snap(st)
        }
        let book = app.buttons["openLabBook"]
        if book.exists { book.tap(); sleep(2); snap("labbook"); say("H", "lab book", app.descendants(matching: .any)["labBook"].label) }
        app.terminate()
    }

    // MARK: 9. the real yard art and the new grow rooms together: memory along the way, map at the end
    @MainActor func testI_RealYardMemory() {
        let app = launch(["-yardArt", "-newGrowRooms", "-growTest", "-demo"])
        let home = app.otherElements["home"], map = app.otherElements["map"], grow = app.otherElements["grow"], lab = app.otherElements["lab"]
        waitFor(home, "station map_table", 40); sleep(6); say("I", "cottage", v(home))
        tapChip(app, "door_out"); sleep(2); app.buttons["goYard"].tap(); waitFor(home, "W44 yard art", 90); waitFor(home, "station room", 10); sleep(4)
        say("I", "yard real", v(home)); snap("I01_yard_real")
        if let p = point("area outbuilding", in: v(home)) { app.coordinate(withNormalizedOffset: p).tap(); sleep(2) }
        if app.buttons["goGrow"].waitForExistence(timeout: 5) { app.buttons["goGrow"].tap() }
        _ = grow.waitForExistence(timeout: 60); waitFor(grow, "rooms new", 120); sleep(8)
        say("I", "grow new rooms", where_(app)); snap("I02_grow_new_rooms")
        app.buttons["leaveGrow"].tap(); sleep(5); say("I", "yard after grow", where_(app)); snap("I03_yard_after_grow")
        app.buttons["home_lab"].tap(); _ = lab.waitForExistence(timeout: 30); sleep(5); say("I", "lab", where_(app)); snap("I04_lab")
        app.buttons["leaveLab"].tap(); sleep(5)
        tapChip(app, "door_in"); sleep(2); app.buttons["goCottage"].tap(); waitFor(home, "cottage |", 30); sleep(2)
        tapChip(app, "map_table"); sleep(3); say("I", "cottage table", v(home)); snap("I05_cottage_table_after_all")
        app.buttons["openTableMap"].tap(); waitFor(map, "baked x", 30); sleep(3)
        say("I", "map after all", where_(app)); snap("I06_map_after_all")
        app.terminate()
        // relaunch: the save left in the yard? (opens in the cottage by V75)
        let a2 = launch(["-yardArt", "-demo"], fresh: false); sleep(15)
        say("I", "relaunch", where_(a2)); snap("I07_relaunch")
        a2.terminate()
    }

    // MARK: 10. the real yard at eye level: basket pop-out, stand, garden, log bed close-up, decorating
    @MainActor func testJ_RealYardStations() {
        let app = launch(["-yardArt", "-yard", "-allFinds", "-homeTest", "-logBedTest", "-coins", "500"])
        let home = app.otherElements["home"]
        waitFor(home, "W44 yard art", 90); waitFor(home, "station room", 10); sleep(4)
        if let p = point("area storage_basket", in: v(home)) { app.coordinate(withNormalizedOffset: p).tap() }
        waitFor(home, "station storage_basket", 5); sleep(2); snap("J01_real_basket_before_pop")
        if let p = point("station storage_basket", in: v(home)) { app.coordinate(withNormalizedOffset: p).tap() }
        waitFor(home, "popped yes", 5); sleep(1); say("J", "popped", v(home)); snap("J02_real_basket_popped")
        if let s = v(home).range(of: "shroom ") {
            let id = v(home)[s.upperBound...].split(separator: " ").first.map(String.init) ?? ""
            if let sp = point("shroom \(id)", in: v(home)) { app.coordinate(withNormalizedOffset: sp).tap(); sleep(1); snap("J03_real_slip") }
            if app.buttons["heldStall"].waitForExistence(timeout: 3) { app.buttons["heldStall"].tap(); sleep(1) }
        }
        tapChip(app, "farm_stand"); sleep(3); say("J", "stand", v(home)); snap("J04_real_farm_stand")
        if app.buttons["closeStall"].exists { app.buttons["closeStall"].tap(); sleep(1) }
        tapChip(app, "bed_logs"); waitFor(home, "station garden", 10); sleep(3); say("J", "garden", v(home)); snap("J05_real_garden")
        if let p = point("bed bed_logs", in: v(home)) { app.coordinate(withNormalizedOffset: p).tap() }
        waitFor(home, "station bed_logs", 10); sleep(3)
        for i in 0..<3 { if let a = pt("drill", v(home)), let b = pt("log", v(home)) { drag(app, a, b); waitFor(home, "| holes \(i + 1)", 5) } }
        for k in 0..<2 { if let a = pt("dish", v(home)), let b = pt("hole \(k)", v(home)) { drag(app, a, b); waitFor(home, "| plugs \(k + 1)", 5) } }
        sleep(1); say("J", "log bed", v(home)); snap("J06_real_logbed_3holes_2plugs")
        app.buttons["homeBack"].tap(); sleep(2); app.buttons["homeBack"].tap(); sleep(2)
        if app.buttons["decorate"].waitForExistence(timeout: 5) { app.buttons["decorate"].tap(); sleep(2)
            let fern = app.descendants(matching: .any)["yard_fern"]
            if fern.waitForExistence(timeout: 5) { fern.tap(); sleep(1); app.coordinate(withNormalizedOffset: CGVector(dx: 0.45, dy: 0.40)).tap(); sleep(2) }
            say("J", "decor", v(home)); snap("J07_real_decor_fern")
        } else { say("J", "no decorate button", v(home)); snap("J07_no_decorate") }
        app.terminate()
    }

    // MARK: 11. leave the app (home screen) and come back in each place
    func bounce(_ app: XCUIApplication, _ name: String) {
        XCUIDevice.shared.press(.home); sleep(6)
        app.activate(); sleep(4)
        say("K", "back from home screen at \(name)", where_(app)); snap("K_\(name)")
    }
    @MainActor func testK_BackgroundAndReturn() {
        let app = launch(["-yardArt", "-demo"])
        let home = app.otherElements["home"], map = app.otherElements["map"], world = app.otherElements["world"]
        waitFor(home, "station map_table", 40); sleep(6)
        bounce(app, "01_cottage_table")
        app.buttons["openTableMap"].tap(); waitFor(map, "baked x", 30); sleep(2)
        bounce(app, "02_map")
        app.buttons["pin_D1"].tap(); sleep(1); app.buttons["stand_D1S1"].tap(); waitFor(world, "baked x", 90); sleep(3)
        bounce(app, "03_forest")
        app.buttons["leaveForest"].tap(); waitFor(map, "baked x", 30); sleep(2)
        app.buttons["goHome"].tap(); waitFor(home, "station map_table", 20); sleep(2)
        tapChip(app, "door_out"); sleep(2); app.buttons["goYard"].tap(); waitFor(home, "W44 yard art", 90); sleep(4)
        bounce(app, "04_yard_real")
        tapChip(app, "door_in"); sleep(2); app.buttons["goCottage"].tap(); waitFor(home, "cottage |", 30); sleep(1)
        tapChip(app, "map_table"); sleep(3)
        bounce(app, "05_cottage_table_after_yard")
        app.buttons["openTableMap"].tap(); waitFor(map, "baked x", 30); sleep(3)
        say("K", "map after yard and bounce", where_(app)); snap("K_06_map_after_yard_bounce")
        app.buttons["home_lab"].firstMatch.exists ? () : ()
        app.terminate()
    }

    // MARK: 12. rapid taps on buttons that spend coins
    func coins(_ app: XCUIApplication) -> Int { Int(app.descendants(matching: .any)["homeCoins"].label.filter(\.isNumber)) ?? -1 }
    @MainActor func testL_RapidSpendTaps() {
        let app = launch(["-yard", "-coins", "4000"])
        let home = app.otherElements["home"]
        waitFor(home, "station room", 60); sleep(3)
        let c0 = coins(app)
        // bed: Build it x6 fast
        tapChip(app, "bed_logs"); waitFor(home, "station garden", 10); sleep(2)
        if let p = point("bed bed_logs", in: v(home)) { app.coordinate(withNormalizedOffset: p).tap() }
        waitFor(home, "station bed_logs", 10); sleep(2)
        let b = app.buttons["buildBed"]
        if b.waitForExistence(timeout: 5) { let f = b.frame, w = app.windows.firstMatch.frame; let c = app.coordinate(withNormalizedOffset: CGVector(dx: f.midX / w.width, dy: f.midY / w.height)); for _ in 0..<6 { c.tap() } }
        sleep(3); let c1 = coins(app); say("L", "bed built x6 taps: coins \(c0) -> \(c1) (log bed 60)", v(home)); snap("L01_bed_rapid")
        // outbuilding: Build a shed x5 fast (shed 500, insulated 3000)
        app.buttons["homeBack"].tap(); sleep(2); app.buttons["homeBack"].tap(); sleep(2)
        if let p = point("area outbuilding", in: v(home)) { app.coordinate(withNormalizedOffset: p).tap(); sleep(3) }
        let o = app.buttons["buildOutbuilding"]
        if o.waitForExistence(timeout: 5) { let f = o.frame, w = app.windows.firstMatch.frame; let c = app.coordinate(withNormalizedOffset: CGVector(dx: f.midX / w.width, dy: f.midY / w.height)); for _ in 0..<5 { c.tap() } }
        sleep(3); let c2 = coins(app)
        let lbl = app.staticTexts.matching(NSPredicate(format: "label CONTAINS[c] 'Climate' OR label CONTAINS[c] 'Shed' OR label CONTAINS[c] 'Insulated'")).firstMatch
        say("L", "outbuilding x5 taps: coins \(c1) -> \(c2)", (lbl.exists ? lbl.label : "") + " | " + v(home)); snap("L02_outbuilding_rapid")
        app.terminate()
        // decorations: one card, five fast ground taps at spread points
        let a2 = launch(["-yard", "-coins", "100", "-homeDecorate"])
        let h2 = a2.otherElements["home"]
        waitFor(h2, "station room", 60)
        let fern = a2.descendants(matching: .any)["yard_fern"]
        if fern.waitForExistence(timeout: 10) {
            sleep(2); let d0 = coins(a2); fern.tap(); sleep(1)
            for (x, y) in [(0.30, 0.35), (0.55, 0.35), (0.30, 0.55), (0.55, 0.55), (0.42, 0.45), (0.65, 0.45)] { a2.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)).tap() }
            sleep(2); say("L", "fern card + 6 fast ground taps: coins \(d0) -> \(coins(a2)) (fern 20)", v(h2)); snap("L03_decor_rapid")
        }
        a2.terminate()
    }

    // MARK: 13. a plain double tap (two taps ~0.15 s apart) on Build a shed and on Build it
    @MainActor func testM_DoubleTap() {
        let app = launch(["-yard", "-coins", "4000"])
        let home = app.otherElements["home"]
        waitFor(home, "station room", 60); sleep(3)
        if let p = point("area outbuilding", in: v(home)) { app.coordinate(withNormalizedOffset: p).tap(); sleep(3) }
        snap("M01_shed_before")
        let o = app.buttons["buildOutbuilding"]
        let c0 = coins(app)
        if o.waitForExistence(timeout: 5) { let f = o.frame, w = app.windows.firstMatch.frame
            let c = app.coordinate(withNormalizedOffset: CGVector(dx: f.midX / w.width, dy: f.midY / w.height))
            c.tap(); usleep(150_000); c.tap() }
        sleep(2); let c1 = coins(app)
        say("M", "double tap Build a shed: coins \(c0) -> \(c1) (shed 500)", v(home)); snap("M02_shed_double_tap")
        app.buttons["homeBack"].tap(); sleep(2)
        tapChip(app, "bed_logs"); waitFor(home, "station garden", 10); sleep(2)
        if let p = point("bed bed_logs", in: v(home)) { app.coordinate(withNormalizedOffset: p).tap() }
        waitFor(home, "station bed_logs", 10); sleep(2)
        let b = app.buttons["buildBed"]
        if b.waitForExistence(timeout: 5) { let f = b.frame, w = app.windows.firstMatch.frame
            let c = app.coordinate(withNormalizedOffset: CGVector(dx: f.midX / w.width, dy: f.midY / w.height))
            c.tap(); usleep(150_000); c.tap() }
        usleep(500_000); snap("M03_bed_double_tap_0_5s"); sleep(2)
        say("M", "double tap Build it: coins \(c1) -> \(coins(app))", v(home)); snap("M04_bed_double_tap")
        app.terminate()
    }

    // MARK: 14. double tap on the farm stand's locked crate
    @MainActor func testN_CrateDoubleTap() {
        let app = launch(["-yard", "-coins", "4000"])
        let home = app.otherElements["home"]
        waitFor(home, "station room", 60); sleep(3)
        tapChip(app, "farm_stand"); sleep(3)
        let b = app.buttons["buyCrate"]
        let c0 = coins(app)
        snap("N01_stand_before")
        if b.waitForExistence(timeout: 5) { let f = b.frame, w = app.windows.firstMatch.frame
            let c = app.coordinate(withNormalizedOffset: CGVector(dx: f.midX / w.width, dy: f.midY / w.height))
            c.tap(); usleep(150_000); c.tap() } else { say("N", "no buyCrate", v(home)) }
        sleep(2)
        say("N", "double tap locked crate: coins \(c0) -> \(coins(app))", v(home)); snap("N02_crate_double_tap")
        app.terminate()
    }
    /// The wait from a tap to the place showing, by the test's own clock: "PT|<walk>|wait <what> <s>s ok|<line>".
    @discardableResult
    func timed(_ walk: String, _ what: String, _ e: XCUIElement, _ text: String, _ seconds: Double = 60, _ tap: () -> Void) -> Bool {
        let t0 = Date(); tap()
        let ok = waitFor(e, text, seconds)
        say(walk, String(format: "wait %@ %.1fs %@", what, Date().timeIntervalSince(t0), ok ? "ok" : "TIMEOUT"), v(e))
        return ok
    }
    func count(_ s: String, _ re: String) -> Int { ints(s, re).first ?? -1 }

    // MARK: 15. the lab, Luke's words first (V154): every station, the dish list on arrival (G1), Ready to cut,
    // To fridge (asks first), the fridge card, Freezer tube, the freezer rack and box, thaw twice from one tube (G11),
    // leave. Buttons and taps only; the cuts by hand are the named touch tests' job (W261, W270, W214, LabTouchTest).
    @MainActor func testP_LabDishPath() {
        let t0 = Date()
        let app = launch(["-allFinds", "-labTest", "-coldTest", "-lab", "-labStation", "incubator", "-debug"])
        let lab = app.otherElements["lab"]
        _ = lab.waitForExistence(timeout: 60)
        let ok = waitFor(lab, "station incubator", 90)
        say("P", String(format: "wait launch->lab incubator %.1fs %@", Date().timeIntervalSince(t0), ok ? "ok" : "TIMEOUT"), v(lab))
        sleep(2); snap("P01_incubator_arrive")
        let tags = app.buttons.matching(NSPredicate(format: "identifier BEGINSWITH 'readyToCut_'"))
        let rows = app.descendants(matching: .any).matching(NSPredicate(format: "identifier BEGINSWITH 'dishRow_'"))
        say("P", "dish list on arrival, no dish held: rows \(rows.count) readyToCut tags \(tags.count)", v(lab))
        for st in ["flow_hood", "fridge", "dna", "freezer_80", "incubator"] {   // freezer_80: no chip expected (G7); logged
            let b = app.buttons["station_\(st)"]
            if b.waitForExistence(timeout: 3) { timed("P", "station \(st)", lab, "station \(st)", 15) { b.tap() }; sleep(2); snap("P02_station_\(st)") }
            else { say("P", "NO station_\(st) button", v(lab)) }
        }
        say("P", "dish list back at incubator: rows \(rows.count) readyToCut tags \(tags.count)", v(lab))
        let ids = tags.allElementsBoundByIndex.compactMap { Int($0.identifier.dropFirst("readyToCut_".count)) }.sorted()
        say("P", "ready-to-cut ids \(ids)", v(lab))
        if let id = ids.first {
            timed("P", "readyToCut \(id) -> hood", lab, "station flow_hood", 15) { app.buttons["readyToCut_\(id)"].tap() }
            sleep(2); snap("P03_ready_to_cut_at_hood"); say("P", "hood after ready to cut", v(lab))
            if app.buttons["station_incubator"].waitForExistence(timeout: 3) {
                timed("P", "back to incubator", lab, "station incubator", 15) { app.buttons["station_incubator"].tap() }; sleep(2)
            }
        } else { snap("P03_no_ready_to_cut") }
        let fr = app.buttons.matching(NSPredicate(format: "identifier BEGINSWITH 'toFridge_'")).firstMatch
        if fr.waitForExistence(timeout: 5) {
            let fid = String(fr.identifier.dropFirst("toFridge_".count))
            fr.tap(); sleep(1); snap("P04_to_fridge_asks")
            let yes = app.buttons["toFridgeYes_\(fid)"]
            say("P", "to fridge \(fid) asks first: \(yes.exists)", v(lab))
            if yes.exists { yes.tap(); sleep(2); snap("P05_to_fridge_done"); say("P", "after to fridge yes", v(lab)) }
        } else { say("P", "no toFridge button in the list", v(lab)); snap("P04_no_to_fridge") }
        if app.buttons["station_fridge"].exists { timed("P", "station fridge again", lab, "station fridge", 15) { app.buttons["station_fridge"].tap() }; sleep(2) }
        if let h = pt("handle fridge", v(lab)) { app.coordinate(withNormalizedOffset: h).tap(); waitFor(lab, "fridge open", 5); sleep(2) }
        snap("P06_fridge_open")
        let fids = ints(v(lab), " fdish(\\d+) ")
        say("P", "fridge dishes \(fids)", v(lab))
        var tubeOffered = false
        for id in fids.sorted() where !tubeOffered {
            if let p = pt("fdish\(id)", v(lab)) { app.coordinate(withNormalizedOffset: p).tap() }
            if waitFor(lab, "fpick \(id)", 3) {
                let names = ["fridgeReculture", "fridgeFreezerTube", "fridgeBin"].filter { app.buttons[$0].exists }
                let labels = app.buttons.allElementsBoundByIndex.map(\.label).filter { !$0.isEmpty }.prefix(24)
                say("P", "fridge card \(id) ids \(names) labels \(Array(labels))", v(lab))
                snap("P07_fridge_card_\(id)")
                if app.buttons["fridgeFreezerTube"].exists {
                    tubeOffered = true
                    timed("P", "fridge Freezer tube -> hood", lab, "station flow_hood", 15) { app.buttons["fridgeFreezerTube"].tap() }
                    sleep(3); snap("P08_tube_at_hood"); say("P", "hood with tube", v(lab))
                }
            }
        }
        // the freezer has no station chip: back out to the room (count the taps), then tap the freezer itself
        if app.buttons["station_freezer_80"].exists {
            timed("P", "station freezer by chip", lab, "station freezer_80", 15) { app.buttons["station_freezer_80"].tap() }; sleep(2)
        } else {
            var backs = 0
            while !v(lab).contains("station room"), backs < 4, app.buttons["labBack"].exists { app.buttons["labBack"].tap(); sleep(2); backs += 1 }
            say("P", "to the freezer: \(backs) Back taps to the room, no freezer chip", v(lab)); snap("P09a_room_for_freezer")
            if let f = pt("top freezer_80", v(lab)) ?? pt("at freezer_80", v(lab)) {
                timed("P", "room -> freezer by tap", lab, "station freezer_80", 15) { app.coordinate(withNormalizedOffset: f).tap() }; sleep(2)
            } else { say("P", "NO freezer spot in the room line", v(lab)) }
        }
        if let h = pt("handle freezer_80", v(lab)) { app.coordinate(withNormalizedOffset: h).tap(); waitFor(lab, "freezer_80 open", 4); sleep(3) }
        snap("P09_freezer_open"); say("P", "freezer open", v(lab))
        if let r = pt("mv freezer_80_rack_0_0", v(lab)) { app.coordinate(withNormalizedOffset: r).withOffset(CGVector(dx: 0, dy: 20)).tap(); waitFor(lab, "opened freezer_80_rack_0_0", 4); sleep(2) }
        if let l = pt("boxlid0", v(lab)) { app.coordinate(withNormalizedOffset: l).tap(); waitFor(lab, "lid0 open", 4); sleep(1) }
        snap("P10_freezer_rack_box")
        let tids = ints(v(lab), " tube(\\d+) [0-9.]+,")
        if let tid = tids.max(), let p = pt("tube\(tid)", v(lab)) {
            app.coordinate(withNormalizedOffset: p).tap(); waitFor(lab, "tpick \(tid)", 4); sleep(1); snap("P11_tube_card")
            let thaw = app.buttons["thawTube"]
            if thaw.waitForExistence(timeout: 3) {
                let c0 = count(v(lab), "cultures (\\d+)")
                thaw.tap(); sleep(2)
                let c1 = count(v(lab), "cultures (\\d+)")
                if thaw.exists { thaw.tap(); sleep(2) }
                let c2 = count(v(lab), "cultures (\\d+)")
                say("P", "thaw twice from tube \(tid): cultures \(c0) -> \(c1) -> \(c2)", v(lab)); snap("P12_after_two_thaws")
            } else { say("P", "no thawTube on tube \(tid)", v(lab)) }
        } else { say("P", "no seated tube found", v(lab)) }
        if app.buttons["leaveLab"].exists {
            let t1 = Date(); app.buttons["leaveLab"].tap()
            // leaving clears only the lab flag, so the game returns to where the lab was entered from: this walk starts
            // in the lab with -lab over the map (run 2: "map: oregon table" after 30 s of waiting for home, W98)
            let map = app.otherElements["map"]; let ok = map.waitForExistence(timeout: 30)
            say("P", String(format: "wait leave lab -> map %.1fs %@", Date().timeIntervalSince(t1), ok ? "ok" : "TIMEOUT"), where_(app)); sleep(3); snap("P13_after_leave_lab")
        }
        say("P", "end", where_(app))
        app.terminate()
    }
}
