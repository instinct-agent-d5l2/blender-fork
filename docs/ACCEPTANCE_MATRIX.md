# Acceptance execution matrix (post-0069)

This matrix is about execution mode, not results. No Blender runtime was available during this static review.

## 65 `verify_*.py` scripts

| Class | Count | Scripts | Execution boundary |
|---|---:|---|---|
| Background suite | 53 | All `verify_*.py` except the four Linux UI scripts and eight `verify_real_rain_*.py` scripts | Run with `-b --factory-startup --python-exit-code 1` on the full Windows runtime in `brief-workflows.yml`. They are also generally headless-capable on a full Linux build; eight no-Audaspace hierarchy/asset/shot/retarget regressions plus `verify_shots.py` are selected for the Linux lite job. The audio-dependent `verify_hierarchy.py` is reserved for the full Windows runtime. Codec/render-specific cases are not claimed for the lite build. |
| External fixture | 8 | `verify_real_rain_bake.py`, `verify_real_rain_library.py`, `verify_real_rain_onion.py`, `verify_real_rain_package.py`, `verify_real_rain_pose.py`, `verify_real_rain_queue.py`, `verify_real_rain_retarget.py`, `verify_real_rain_tracks.py` | Background-capable, but require the Rain v3.2 `.blend` fixture with the expected `RIG-rain` and `GEO-rain-head` objects. The brief workflow runs them only if `rain_fixture_url` is supplied, and uses `--disable-autoexec`. Otherwise each is explicitly `NOT RUN`. |
| Linux UI | 4 | `verify_first_save_ui_linux.py`, `verify_playback_ui_linux.py`, `verify_save_lifecycle_ui_linux.py`, `verify_save_ui_linux.py` | Not background tests. The Linux build workflow runs save lifecycle and save-state screenshot probes under Xvfb. First-save and playback probes need a person to operate the file dialog/playback controls on a Linux desktop. |

`verify_sampler_camera_state.py` is counted once in the 53-script background inventory but is invoked four times, once for each of `fork_take_compare`, `fork_foot_lock`, `fork_retarget`, and `fork_onion_skin`.

## Unified hierarchy and asset regression subset

The following eight no-Audaspace tests run in Linux lite smoke. The Windows full background suite also runs `verify_retarget.py`; the Windows build smoke additionally runs the eight hierarchy/asset/shot core tests. `verify_hierarchy.py` creates a sound strip and is deliberately excluded from the Linux lite job because that build has no Audaspace:

- `verify_assets.py`
- `verify_asset_tags.py`
- `verify_asset_replace.py`
- `verify_unified_hierarchy.py`
- `verify_sequence_hierarchy_shots.py`
- `verify_shot_manager_scope.py`
- `verify_shot_range_consistency.py`
- `verify_retarget.py`

These exercise data and operator behavior. They do not prove the panel is visually positioned in the intended location, nor do they simulate a human drag from the Asset Browser.

## GUI-only acceptance

`docs/GUI_ACCEPTANCE_HIERARCHY_ASSETS.md` is the manual desktop protocol for the shared Scene + Sequence panel, shift multi-select, native Asset Browser drag/drop, safe replacement, undo/redo, save/reopen, and both workspaces. This must be performed in a real interactive Blender window. No current Python test intercepts or substitutes for Blender's native internal Asset Browser drag/drop.

The hierarchy panel uses `VIEW_3D` / `UI`, which is the right-hand N-panel. This does not satisfy a strict left Outliner/toolbar placement requirement. Its registration is covered by `verify_unified_hierarchy.py`; actual visibility, location, Shift-click behavior and native Asset Browser drag/drop remain GUI acceptance items.

## Non-test utilities in `tools/`

There are 70 tool entries in the source snapshot before adding `verify_unified_hierarchy.py`: 64 verification scripts plus `build_workspaces.py`, `demo_build.py`, `feature-test-notes.md`, `nsis_manifest.py`, `package-smaller.ps1`, and `update-doc-inventory.py`. After adding the unified hierarchy verifier, there are 71 tool entries and 65 verification scripts.

- `nsis_manifest.py` is exercised by the Windows NSIS packaging job.
- `package-smaller.ps1` is exercised by `smaller-windows.yml` against a successful full-build artifact.
- `update-doc-inventory.py` generates `docs/MODIFICATIONS.md` and `docs/TESTS.md`.
- `build_workspaces.py` and `demo_build.py` are interactive build/demo helpers, not acceptance tests; they use local `/tmp/fork` paths and are not CI-ready as generic utilities.
- `feature-test-notes.md` is documentation, not an executable script.

The earlier post-0066 text snapshot omitted `docs/LOCAL_TEST_NOTES.md`, but that file exists in the repository. The earlier 404 came from checking the repository root rather than the `docs/` directory. This post-0069 snapshot includes the notes at the correct path, and `docs/TESTS.md` links to it relative to the documentation directory.
