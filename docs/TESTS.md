# Acceptance script inventory

The [local test notes](LOCAL_TEST_NOTES.md) record selected local runtime and desktop evidence, including environment and acceptance limits. They are historical evidence, not a substitute for the exact CI run or a current package acceptance.

Inventory is generated from repository files. Presence is not a passing result. Consult the exact workflow run and source revision for results. Synthetic fixtures do not prove the complete artistic/UI matrix.

| Script | Purpose recorded by the script |
| --- | --- |
| `verify_action_batch.py` | Explicit selected native Action batch libraries, unique files, persistence and failed-batch cleanup. |
| `verify_action_library.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_animation_editing.py` | Evaluate native curve/NLA editing and bake results, not just operator presence. |
| `verify_animation_tracks.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_asset_replace.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_asset_tags.py` | Native asset exact-tag add/remove, no duplicate IDs, reserved metadata preservation and reopen. |
| `verify_assets.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_av_timing.py` | End-to-end synthetic rig + mouth-shape + audio pulse export timing. Not speech recognition, human lip-sync or device playback acceptance. |
| `verify_bake_retention.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_bookmarks.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_camera_bookmarks.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_camera_controls.py` | Evaluate native tracking, focus pulling, lens and composition controls. |
| `verify_camera_transition.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_cinematic_diagnostics.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_clipboard.py` | Native keyframe and strip clipboard acceptance, actual data and pixels. |
| `verify_dependencies.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_dof_render.py` | Actual rendered focus pulling: two identical checker cards at different depths. |
| `verify_face_poses.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_first_save_ui_linux.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_foot_lock.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_hierarchy.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_inspector.py` | Validate inspector RNA bindings per object type and actual context actions. The UI must also be visually checked. No full artistic workflow claim. |
| `verify_layouts.py` | Exercise native layout-only save/append without project replacement. Use only isolated --factory-startup. Not an interactive gesture acceptance test. |
| `verify_mocap.py` | Real BVH source -> animated armature -> exported BVH -> reimport motion. |
| `verify_motion_tools.py` | Actual motion path positions, deterministic procedural modifier, curve decimation. |
| `verify_onion_skin.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_onion_wire_colors.py` | Object-colored onion wire setting is explicit and scoped to one viewport. |
| `verify_phoneme_keys.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_playback_ui_linux.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_pose_library.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_project_package.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_projects.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_real_rain_bake.py` | Genuine Rain selected head/jaw/eye bake geometry and retained source/time. External fixture only, --disable-autoexec. No embedded rig scripts executed. Rain Rig (CC) Blender Foundation / studio.blender.org Source https://studio.blender.org/characters/rain/v3/ , CC-BY4.0. |
| `verify_real_rain_library.py` | Real Rain action-library and pose persistence test, without embedded scripts. Run with --disable-autoexec and Rain v3.2.blend from the official CC-BY4.0 download. Rain Rig (CC) Blender Foundation / studio.blender.org Source: https://studio.blender.org/characters/rain/v3/ |
| `verify_real_rain_onion.py` | Real Rain evaluated deformed-head onion capture and nonmutation check. External fixture, --disable-autoexec. Rain Rig (CC) Blender Foundation / studio.blender.org Source https://studio.blender.org/characters/rain/v3/ , CC-BY4.0. |
| `verify_real_rain_package.py` | Real Rain packed project copy, source hash/path/dirty and declared tile retention. Run on the local Rain CC-BY4.0 fixture with --disable-autoexec. Rain Rig (CC) Blender Foundation / studio.blender.org Source https://studio.blender.org/characters/rain/v3/ |
| `verify_real_rain_pose.py` | Local genuine-character test. Rain Rig (CC) Blender Foundation / studio.blender.org Source https://studio.blender.org/characters/rain/v3/ , CC-BY4.0. No embedded scripts are executed. |
| `verify_real_rain_queue.py` | Local genuine-character test. Rain Rig (CC) Blender Foundation / studio.blender.org Source https://studio.blender.org/characters/rain/v3/ , CC-BY4.0. No embedded scripts are executed. |
| `verify_real_rain_retarget.py` | Real Rain evaluated control rotations to an explicit clean, different-proportion target. External fixture only. Use --disable-autoexec. No embedded rig scripts or geometry bundled. Rain Rig (CC) Blender Foundation / studio.blender.org Source https://studio.blender.org/characters/rain/v3/ , CC-BY4.0. |
| `verify_real_rain_tracks.py` | Real Rain muted whole-track copy and explicit activation preserve evaluated motion. External fixture only with --disable-autoexec. Rain Rig (CC) Blender Foundation / studio.blender.org Source https://studio.blender.org/characters/rain/v3/ , CC-BY4.0. |
| `verify_redo_keymap.py` | Verify actual shipped default keymap data, retaining legacy Redo and catalog precedence. Native keyboard UI trace separately proves move -> Ctrl+Z -> Ctrl+Y at X=1/0/1. |
| `verify_render_queue.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_retarget.py` | Explicit retarget bake, source-state preservation, unsafe-source refusal and fresh-process persistence. Run on Blender 4.2.23 with NLA bake support. |
| `verify_retarget_presets.py` | Explicit project-local retarget bone-map presets, no bake on save, fresh-process reuse. |
| `verify_runtime.py` | Fail-loud full-runtime smoke test. Does not certify interactive workflows. |
| `verify_sample_state.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_sampler_camera_state.py` | Exercise sampling and bake tools against animated camera markers and a manual active camera. Runs the existing behavior suites with additional per-call state checks, including rejected calls. |
| `verify_save_lifecycle_ui_linux.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_save_state.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_save_ui_linux.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_sequence_editing.py` | Actual native clip edit results. Does not prove a unified domain-track editor. |
| `verify_sequence_hierarchy_shots.py` | Hierarchy shot/event groups agree with Shot Manager and preserve native strips/markers. |
| `verify_shot_manager_scope.py` | Shot Manager must not present ordinary events as editable shots. Explicit shots without cameras and native camera cuts remain visible; drawing never mutates markers. |
| `verify_shot_range_consistency.py` | Inferred shot bounds honor explicit missing-camera shots, ignore events, and agree with render range; overrides remain authoritative. |
| `verify_shots.py` | Destructive, isolated test scene only: run Blender with --factory-startup. Tests data operations, native project persistence and measured candidate checks. Does not certify artistic intent, UI gestures or playback/audio sync. |
| `verify_take_compare.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_thumbnails.py` | Full-runtime camera thumbnail pack/reopen and native dissolve pixel smoke. Only on an isolated --factory-startup scene. No interactive workflow claim. |
| `verify_timeline.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_timeline_inspector.py` | Cinematic scene-tab timeline inspector without any selected 3D object, native strip/marker fields. |
| `verify_track_copy.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_track_editing.py` | Actual native NLA track reorder/duplicate and channel expand-collapse. |
| `verify_udim_dependencies.py` | Declared UDIM/UVTILE exact dependencies and packed completeness, not glob inference. |
| `verify_unified_hierarchy.py` | Behavior assertions in the script; inspect its fixtures and limits. |
| `verify_video.py` | Actual H.264/AAC encode then native movie decode. Not device lip-sync acceptance. |
| `verify_workflows.py` | Isolated workflow acceptance probes, not interactive/artistic acceptance. Use --factory-startup --python-exit-code 1. Creates only temporary test data. |

## Results that ground the measured package

Package source `f770f2e`: 26 suites on fresh extraction and fresh installation, library hashes and uninstall passed: https://github.com/instinct-agent-d5l2/blender-fork/actions/runs/43226119614 .

New scripts or source patches added later do not widen that package result. Linux lite and full Windows results must not be mixed. Physical Windows 10, broad artistic workflows and device audio sync remain open.

## Execution classification

See [ACCEPTANCE_MATRIX.md](ACCEPTANCE_MATRIX.md) for the exact background, external-fixture, Linux UI and manual GUI boundaries.
