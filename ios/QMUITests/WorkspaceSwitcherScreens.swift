import XCTest

final class WorkspaceSwitcherScreens: XCTestCase {
  private var app: XCUIApplication!
  private let variant = ProcessInfo.processInfo.environment["SCREENS_VARIANT"] ?? "after"
  private var step = 0

  @MainActor
  private func launch() {
    continueAfterFailure = false
    app = XCUIApplication()
    app.launchArguments = ["-workspaceOrigin", "https://qm.acme.com", "-appearance", "light"]
    app.launchEnvironment["QM_SCREENSHOT_SESSIONS"] =
      "https://qm.acme.com,https://qm.globex.com,https://qm.initech.com"
    app.launch()
  }

  @MainActor
  private func shot(_ name: String) {
    sleep(2)
    step += 1
    let screenshot = XCUIScreen.main.screenshot()
    let file = String(format: "%@-%02d-%@", variant, step, name)
    let attachment = XCTAttachment(screenshot: screenshot)
    attachment.name = file
    attachment.lifetime = .keepAlways
    add(attachment)
    if let home = ProcessInfo.processInfo.environment["SIMULATOR_HOST_HOME"] {
      let folder = URL(fileURLWithPath: home).appendingPathComponent("screens")
      try? FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
      try? screenshot.pngRepresentation.write(to: folder.appendingPathComponent(file + ".png"))
    }
  }

  @MainActor
  private func tap(_ element: XCUIElement, _ what: String) {
    XCTAssertTrue(element.waitForExistence(timeout: 30), "Never found \(what)")
    element.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5)).tap()
  }

  @MainActor
  private func openConversations() {
    let nav = app.buttons["Conversations"].firstMatch
    XCTAssertTrue(nav.waitForExistence(timeout: 30))
    if !nav.isSelected { tap(nav, "the Conversations tab") }
    XCTAssertTrue(app.buttons["Account and settings"].firstMatch.waitForExistence(timeout: 30))
    sleep(1)
  }

  @MainActor
  private func openPicker(_ label: String) {
    openConversations()
    tap(app.buttons["Account and settings"].firstMatch, "the account menu")
    shot(label + "-account-menu")
    tap(app.buttons["Change workspace"].firstMatch, "Change workspace")
  }

  @MainActor
  func testWorkspaceSwitcher() {
    launch()
    let deadline = Date().addingTimeInterval(120)
    while !app.buttons["Conversations"].exists && Date() < deadline {
      let retry = app.buttons["Try again"]
      if retry.exists { retry.tap() }
      sleep(3)
    }
    XCTAssertTrue(app.buttons["Conversations"].exists, "The first workspace never loaded")
    sleep(3)
    openConversations()
    shot("acme-conversations")
    openPicker("acme")
    shot("picker")
    app.swipeUp()
    shot("picker-expanded")
    guard variant == "after" else { return }

    tap(app.buttons["Options for qm.initech.com"], "the qm.initech.com row menu")
    shot("row-menu")
    tap(app.buttons["Sign out"].firstMatch, "the row's Sign out item")
    shot("sign-out-confirmation")
    tap(app.buttons["Sign out"].firstMatch, "the confirmation's Sign out button")
    let gone = NSPredicate(format: "exists == false")
    expectation(for: gone, evaluatedWith: app.buttons["Options for qm.initech.com"])
    waitForExpectations(timeout: 30)
    shot("after-signing-out-of-initech")

    tap(app.buttons["qm.globex.com"].firstMatch, "the qm.globex.com row")
    sleep(4)
    openConversations()
    XCTAssertTrue(app.staticTexts["Supplier contract renewal"].waitForExistence(timeout: 30))
    shot("globex-conversations")
    openPicker("globex")
    shot("picker-on-globex")

    tap(app.buttons["qm.acme.com"].firstMatch, "the qm.acme.com row")
    sleep(4)
    openConversations()
    XCTAssertTrue(
      app.staticTexts["Hiring plan for the platform team"].waitForExistence(timeout: 30))
    shot("back-on-acme")
  }
}
