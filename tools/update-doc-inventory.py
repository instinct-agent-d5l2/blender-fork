"""Generate the exact local patch/source and acceptance-script inventories."""
from pathlib import Path
import hashlib
import re

root = Path(__file__).resolve().parents[1]
docs_dir = root / "docs"
local_notes = docs_dir / "LOCAL_TEST_NOTES.md"

# The repository's local evidence file is part of the documentation contract.
# Validate it before writing either generated document so a partial update
# cannot silently remove the link or claim the file is absent.
if not local_notes.is_file():
    raise FileNotFoundError(
        "Required local evidence notes are missing: "
        "docs/LOCAL_TEST_NOTES.md"
    )

patches = sorted((root / "patches").glob("*.patch"))
paths = {}
lines = [
    "# Patch and modified-source manifest",
    "",
    "Generated from the checked-in patch files. Paths are upstream Blender source paths, not claims that every change has passed a fresh full-source compile.",
    "",
    "| Patch | SHA256 | Source paths |",
    "| --- | --- | --- |",
]

for patch in patches:
    targets = re.findall(r"^\+\+\+ b/(.+)$", patch.read_text(), re.M)
    if not targets:
        raise RuntimeError("Patch has no output source path: " + patch.name)
    for target in targets:
        paths.setdefault(target, []).append(patch.name)
    lines.append(
        "| `" + patch.name + "` | `"
        + hashlib.sha256(patch.read_bytes()).hexdigest()
        + "` | "
        + ", ".join("`" + target + "`" for target in targets)
        + " |"
    )

lines += ["", "## Unique modified source files", ""]
for target in sorted(paths):
    lines.append(
        "- `" + target + "`: " + ", ".join(paths[target])
    )

lines += [
    "",
    "## Binary assets",
    "",
    "- `fork-assets/startup.blend`",
    "- `fork-assets/layout-templates/fork-workspaces.blend`",
    "- `fork-assets/layout-templates/stock-workspaces.blend`",
    "- `fork-assets/shot_animation2.png`",
    "- `fork-assets/shot_cinematics2.png`",
    "- `fork-assets/wireframe-proof-animation.png`",
    "- `fork-assets/wireframe-proof-cinematics.png`",
    "",
    "Installer configuration and acceptance/build scripts are separate repository files. This manifest does not claim binary identity or upstream API compatibility.",
    "",
]
(docs_dir / "MODIFICATIONS.md").write_text("\n".join(lines))

lines = [
    "# Acceptance script inventory",
    "",
    "The [local test notes](LOCAL_TEST_NOTES.md) record selected local runtime and desktop evidence, including environment and acceptance limits. They are historical evidence, not a substitute for the exact CI run or a current package acceptance.",
    "",
    "Inventory is generated from repository files. Presence is not a passing result. Consult the exact workflow run and source revision for results. Synthetic fixtures do not prove the complete artistic/UI matrix.",
    "",
    "| Script | Purpose recorded by the script |",
    "| --- | --- |",
]

for script in sorted((root / "tools").glob("verify_*.py")):
    source = script.read_text()
    match = re.match(r'"""([\s\S]*?)"""', source)
    purpose = (
        " ".join(match.group(1).split())
        if match
        else "Behavior assertions in the script; inspect its fixtures and limits."
    )
    lines.append(
        "| `" + script.name + "` | " + purpose.replace("|", "/") + " |"
    )

lines += [
    "",
    "## Results that ground the measured package",
    "",
    "Package source `f770f2e`: 26 suites on fresh extraction and fresh installation, library hashes and uninstall passed: https://github.com/instinct-agent-d5l2/blender-fork/actions/runs/43226119614 .",
    "",
    "New scripts or source patches added later do not widen that package result. Linux lite and full Windows results must not be mixed. Physical Windows 10, broad artistic workflows and device audio sync remain open.",
    "",
    "## Execution classification",
    "",
    "See [ACCEPTANCE_MATRIX.md](ACCEPTANCE_MATRIX.md) for the exact background, external-fixture, Linux UI and manual GUI boundaries.",
    "",
]
(docs_dir / "TESTS.md").write_text("\n".join(lines))

print(
    "DOCUMENTED_PATCHES", len(patches),
    "UNIQUE_UPSTREAM_PATHS", len(paths),
    "TEST_SCRIPTS", len(list((root / "tools").glob("verify_*.py"))),
    "LOCAL_NOTES", local_notes.relative_to(root),
)
