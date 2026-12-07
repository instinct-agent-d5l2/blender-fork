# Build and acceptance workflow

## Source and patch chain

The fork is based on Blender `v4.2.23`. The build workflows fetch that exact upstream tag and apply every `patches/*.patch` file in lexical filename order. The current chain ends at `0069`. New patch IDs must remain lexically ordered and must be included in `docs/MODIFICATIONS.md` by running `python tools/update-doc-inventory.py`.

The source repository must contain these binary files. They are required for the complete workspace/layout behavior and the build fails loudly if any are missing:

- `fork-assets/startup.blend`
- `fork-assets/layout-templates/fork-workspaces.blend`
- `fork-assets/layout-templates/stock-workspaces.blend`

The four PNGs listed in `REPO_MANIFEST.txt` are proof/visual assets and are not copied into the Blender runtime by the current build workflow.

## Apply the full patch chain locally

From a clean Blender 4.2.23 source checkout, with the fork repository available at `$FORK_REPO`:

```sh
cd "$BLENDER_SRC"
for patch in "$FORK_REPO"/patches/*.patch; do
  git apply --check "$patch" || exit 1
  git apply "$patch" || exit 1
done
mkdir -p release/datafiles scripts/startup/fork_layout_templates
cp "$FORK_REPO/fork-assets/startup.blend" release/datafiles/
cp "$FORK_REPO"/fork-assets/layout-templates/*.blend scripts/startup/fork_layout_templates/
git diff --check
```

The patch loop applies 0002–0069 in lexical order. The three `.blend` files must exist; do not replace them with empty files or skip their copy.

## Linux build

Push a change to a non-ignored source/patch path or dispatch **Build Blender Fork** manually. The Linux job builds the lite target, runs the no-Audaspace core hierarchy/asset regression group (the sound-strip hierarchy test, `verify_hierarchy.py`, is reserved for the full Windows runtime), runs the two unattended Linux UI probes under Xvfb, and uploads a Linux executable/runtime artifact. This is not a full Windows package and does not prove codec, installer or physical Windows compatibility.

## Windows full build

Manually dispatch **Build Blender Fork**. The Windows job fetches Blender 4.2.23 and its 4.2 precompiled libraries, applies the full patch chain, builds and installs the full runtime, runs runtime/shot/thumbnail and core hierarchy/asset acceptance, creates the portable ZIP, and builds/tests the Inno Setup and NSIS installers. No release or publication is performed.

The job uploads `blender-fork-windows-portable` even when a later installer test fails, so the brief acceptance workflow independently checks that the selected build run concluded successfully before downloading its artifact. Do not use an artifact from a failed build run.

## Full background acceptance

After a successful Windows build for the exact commit, dispatch **Brief workflow acceptance probes** and supply that build run ID. The workflow classifies all `tools/verify_*.py` scripts and runs the background-compatible group. It emits per-script process-level `RESULT` lines and retains each exact log. A process-level pass means the script exited zero; it is not a substitute for reading its assertions/output.

The eight `verify_real_rain_*.py` scripts require the external Rain v3.2 `.blend` fixture. The brief workflow leaves them `NOT RUN` unless a direct `.blend` URL is supplied in `rain_fixture_url`. The fixture is loaded with `--disable-autoexec`. Verify its provenance and hash separately before relying on those results.

The four `verify_*_ui_linux.py` scripts are Linux UI tests, not Windows background tests. `verify_save_ui_linux.py` and `verify_save_lifecycle_ui_linux.py` are run by the Linux workflow under Xvfb. `verify_first_save_ui_linux.py` and `verify_playback_ui_linux.py` require a person to interact with the file dialog or playback controls and remain manual Linux GUI checks.

## Smaller package workflow

Dispatch **Smaller single Windows download** with the successful full build run ID for the exact commit. It consumes the already patched portable artifact; it must not reapply old patch layers to an installed runtime. `tools/package-smaller.ps1` removes only its enumerated development/debug/cache payload, builds the small Inno and 7-Zip candidates, verifies archive integrity, extracts and tests both, then tests install/uninstall. It does not authorize release or establish the 150 MB target unless the measured artifact size proves it.

## Exact local commands

From the repository root, after installing Python 3 and a Blender 4.2.23 executable:

```sh
python tools/update-doc-inventory.py
python -m py_compile tools/*.py scripts/startup/fork_*.py fork-assets/fork_ui_addon.py
```

On a Linux full Blender build, set `BLENDER_BIN` to that executable and run the core tests:

```sh
for test in \
  verify_hierarchy.py verify_assets.py verify_asset_tags.py verify_asset_replace.py \
  verify_unified_hierarchy.py verify_sequence_hierarchy_shots.py \
  verify_shot_manager_scope.py verify_shot_range_consistency.py; do
  "$BLENDER_BIN" -b --factory-startup --python-exit-code 1 --python "tools/$test" || exit 1
done
```

The sampler camera guard requires four separate invocations:

```sh
for module in fork_take_compare fork_foot_lock fork_retarget fork_onion_skin; do
  "$BLENDER_BIN" -b --factory-startup --python-exit-code 1 \
    --python tools/verify_sampler_camera_state.py -- "$module" || exit 1
done
```

Do not run `verify_real_rain_*.py` against the default cube scene. Load the Rain v3.2 `.blend` first and use `--disable-autoexec`. The two unattended Linux UI probes need a display (CI uses Xvfb); the first-save and playback probes require manual interaction.

## Evidence and release boundary

Keep the exact source commit, patch hashes, Blender build/version, test logs, `RESULT` lines, artifact hashes/byte sizes, installer reports, and GUI screenshots/video. Separate Linux lite, Linux full, Windows full, external-fixture, and interactive GUI evidence. The build workflows do not publish releases. John's explicit approval remains required for delivery/publication.
