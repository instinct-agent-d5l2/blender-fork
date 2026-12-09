# Blender fork: Animation and Cinematics

## Windows download

[Download the Windows build (268 MB, no login needed)](https://nightly.link/instinct-agent-d5l2/blender-fork/actions/runs/48016005597/blender-fork-windows-portable.zip). Unzip the download, then unzip the `blender-fork-windows-portable.zip` inside it, and run `blender.exe`.

Work-in-progress Blender 4.2.23 LTS fork for two primary workspaces using native Blender data. The complete development brief is not finished. Source patches now extend through 0066; this source state has not yet been built or packaged. Public repository for building and testing; no release is published.

- [Build, test and package instructions](docs/BUILD.md)
- [Compatibility and open acceptance limits](docs/COMPATIBILITY.md)
- [Exact patch and modified-source manifest](docs/MODIFICATIONS.md)
- [Acceptance script inventory](docs/TESTS.md)
- [Acceptance execution matrix](docs/ACCEPTANCE_MATRIX.md)

The latest verified packaged source is `f770f2e` (layers 0018-0033 over the full compiled runtime): https://github.com/instinct-agent-d5l2/blender-fork/actions/runs/43226119614 . Later source changes are not automatically in that download. See the build guide for the difference between full compilation, layer acceptance and packaging.

- [Post-0066 static validation report](WORKFLOW_VALIDATION.md)
