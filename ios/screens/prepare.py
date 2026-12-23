from pathlib import Path

ios = Path(__file__).resolve().parent.parent

model = ios / "QM/AppModel.swift"
source = model.read_text()
anchor = "    self.defaults = defaults\n"
assert source.count(anchor) == 1
seed = """    if let seeded = ProcessInfo.processInfo.environment["QM_SCREENSHOT_SESSIONS"] {
      for origin in seeded.split(separator: ",") {
        try? SessionVault(account: String(origin)).write("demo")
      }
    }
"""
model.write_text(source.replace(anchor, anchor + seed))

project = ios / "project.yml"
spec = project.read_text()
target = """  QMUITests:
    type: bundle.ui-testing
    platform: iOS
    sources: [QMUITests]
    dependencies:
      - target: QM
schemes:
"""
assert spec.count("schemes:\n") == 1 and spec.count("      targets: [QMTests]\n") == 1
spec = spec.replace("schemes:\n", target).replace(
    "      targets: [QMTests]\n", "      targets: [QMTests, QMUITests]\n"
)
project.write_text(spec)
