# Patch and modified-source manifest

Generated from the checked-in patch files. Paths are upstream Blender source paths, not claims that every change has passed a fresh full-source compile.

| Patch | SHA256 | Source paths |
| --- | --- | --- |
| `0002-topbar-save-status.patch` | `b072fcb3270ec047332c18a7fd43e7911086750706583686cd92816c40f1c937` | `scripts/startup/bl_ui/space_topbar.py` |
| `0003-window-title.patch` | `b48e12f08f44c2ff9853cf9250e753c109a1e082227ca944b291a98b3b022685` | `source/blender/windowmanager/intern/wm_window.cc` |
| `0004-save-status-states.patch` | `e99005b5d20093f8bb06cbc1a394286a6f036903de1c552dbbb2972f276e86d9` | `scripts/startup/bl_ui/space_topbar.py` |
| `0005-ctrl-s-fork-save.patch` | `e2621f40e507ed7a6e6990c5dcae4a248f9eb6085c05df863375959b567fdf71` | `scripts/presets/keyconfig/keymap_data/blender_default.py` |
| `0006-header-app-identity.patch` | `a95bcc6adc4932032e5fe76aac5c10e59a52e86cd4f856df327f8a3e2c96209a` | `scripts/startup/bl_ui/space_topbar.py` |
| `0007-green-orange-alerts.patch` | `07582d8e9689f5c965866eb116087926b62729ba04b4c6a56a4bcbeb461c82bf` | `source/blender/editors/include/UI_interface_c.hh`, `source/blender/editors/interface/interface_layout.cc`, `source/blender/editors/interface/interface_widgets.cc`, `source/blender/makesrna/intern/rna_ui.cc` |
| `0008-save-colors-exact.patch` | `0f5f1f5853c81d2387cef8fd9cd9cac19172507f1b76979303f1fcecc1d7d241` | `scripts/startup/bl_ui/space_topbar.py` |
| `0009-save-reset-redraw.patch` | `b4effd72681802f132789e983bacb95a9cd785c523cbdabeb327217e9d287b2a` | `scripts/startup/bl_ui/space_topbar.py` |
| `0010-revert-redraw-context.patch` | `b568c145a614a89fb4fbef72ed432c921c92f4494535355180351a615c6b6f57` | `scripts/startup/bl_ui/space_topbar.py` |
| `0011-blue-alert-saving-state.patch` | `5645b3585937bb73ef20aac6003507c5403449f061b9c92fc78ac6f7c99eddb4` | `source/blender/editors/include/UI_interface_c.hh`, `source/blender/editors/interface/interface_layout.cc`, `source/blender/editors/interface/interface_widgets.cc`, `source/blender/makesrna/intern/rna_ui.cc` |
| `0012-topbar-saving-state.patch` | `a67f01fe7944067851cb19c602b7514413ef97c001f279e903000340f4338a17` | `scripts/startup/bl_ui/space_topbar.py` |
| `0013-fork-features-diagnostics-shotmanager.patch` | `6f6eeb7a26acba0dbf792022ba0c69592c5b2b03a9804490e98e2b3dcac7818e` | `scripts/startup/fork_features.py` |
| `0014-save-state-repaint-notifier.patch` | `6682561bb32e770dce897055e995927ca5e0a4c1f2c99d81811730af5f1b2348` | `scripts/startup/bl_ui/space_topbar.py` |
| `0015-save-single-redraw.patch` | `d4f829267080aa5227ea33cbb64d0348996f1cd3de323d451efe6e762e26f5f7` | `scripts/startup/bl_ui/space_topbar.py` |
| `0016-shot-metadata-thumbnails-motion.patch` | `1d5a0e8d34bbe54b15e4ae1f519bad684b621086237743a4b4763dff8d62db0d` | `scripts/startup/fork_features.py` |
| `0017-cycles-explicit-chrono.patch` | `6e4eef9067712f91942bf261d31e5b5779edd56154102e5d8e8a800600507fbf` | `intern/cycles/util/profiling.cpp` |
| `0018-layout-backup-stock-fallback.patch` | `c32ff4726fbadc70fad5f8716a1c62746135e83ffe6f008a32b7dd3c54bd0a93` | `scripts/startup/fork_layouts.py` |
| `0019-contextual-inspector.patch` | `3eba97c9652d9c683c445dbc7e9a8503b4849ef2d3e244b5027069a7b14c9661` | `scripts/startup/fork_inspector.py` |
| `0020-native-timeline-editor-switch.patch` | `72bfc33473cd5336b369e904107b17245aff307c77b12d45d574701f9a01c061` | `scripts/startup/fork_timeline.py` |
| `0021-background-image-render-queue.patch` | `f8c90ed23de790321109f9b3a78c4d747e88c67e31d6e0321bbece63395a150d` | `scripts/startup/fork_render_queue.py` |
| `0022-local-project-favourites-and-versions.patch` | `0438fc3c76e82409b7c7e1364ba5d6b10c80e5f176ee86dd0865e73a00b97f87` | `scripts/startup/fork_projects.py` |
| `0023-native-shared-action-libraries.patch` | `2c8508a710defdd830214d06da427da48edaaf05301ab2e9f1849af85275dc2d` | `scripts/startup/fork_action_library.py` |
| `0024-project-pose-save-search-compare.patch` | `c3bc6ec4873286991373b02a50d9d5578deaa679cc9a0d3901ad49c8a2d47fd2` | `scripts/startup/fork_pose_library.py` |
| `0025-readonly-native-file-dependency-report.patch` | `7d0e5e3910846a8be1efacee6a2ecb7d58b5ba511a51d214462807bb46600f07` | `scripts/startup/fork_dependencies.py` |
| `0026-native-motion-trails-bake-curve-access.patch` | `143e31f40d21618a84aa1b51dfefc6f4d5648a4f3eb5137350700ce8c17a88d7` | `scripts/startup/fork_motion_tools.py` |
| `0027-native-shared-project-asset-browser.patch` | `79ef4650879bba21432299a46afb7e70618193596b83a65279d0d8139ebbec0f` | `scripts/startup/fork_assets.py` |
| `0028-explicit-native-scene-sequence-hierarchy.patch` | `87b55a7a376740c3e0ea760ee00cabe59223cb80d28378fed594c74a5c3cf8f2` | `scripts/startup/fork_hierarchy.py` |
| `0029-safe-native-asset-data-replacement.patch` | `2a34dd6c3b7642888af0fe04e97dc34c921b4337578357cba61580f7d72c568c` | `scripts/startup/fork_asset_replace.py` |
| `0030-evaluated-mesh-onion-snapshots.patch` | `f0f658bc1bb1ac83f62a9e78aeb3a806f770ddda995c98e77c08f13d28ff85c9` | `scripts/startup/fork_onion_skin.py` |
| `0031-native-object-and-face-track-controls.patch` | `e5727c7fce735fb6a300486b62ddced48f2e3dd60b6aa3d3e5d9b30718af0c0a` | `scripts/startup/fork_animation_tracks.py` |
| `0032-project-facial-pose-library.patch` | `007c3782b769b807e392cd8b3e4db6210d2ac4917e89676ecb3fd69e43f7d39b` | `scripts/startup/fork_face_poses.py` |
| `0033-safe-separate-packed-project-copy.patch` | `047ed980150028137c1e52a5c358ca8991f5eb70b2f786ab77091cda07577616` | `scripts/startup/fork_project_package.py` |
| `0034-explicit-timed-phoneme-shape-import.patch` | `a361e352304e7d9c8a751d6727ce6bd3bb702024ce76156b9f1de92f5396e935` | `scripts/startup/fork_phoneme_keys.py` |
| `0035-safe-whole-native-action-track-copy.patch` | `0d87e556d1456fe8984650dc7d6c7431a02d4418f05ce7956bb93fd476f7f60b` | `scripts/startup/fork_track_copy.py` |
| `0036-scene-frame-bookmarks.patch` | `a2d394ff53484edb42af9e5cd82888e2624d37942f46dbef605b41ef9a0313ac` | `scripts/startup/fork_bookmarks.py` |
| `0037-explicit-world-rotation-retarget-bake.patch` | `3ffb55f2f9e8ed2228ddde90a19512b1e05e13fafff58b4dc2aa0e5ac7d6a746` | `scripts/startup/fork_retarget.py` |
| `0038-cinematic-diagnostics-marker-media-range-corrections.patch` | `212672d57f7275e1f11b4a0066c06c72347032b2e5e02ee8ee8eadf9c3e7a66d` | `scripts/startup/fork_diagnostic_fixes.py` |
| `0039-independent-camera-view-bookmarks.patch` | `6aa338dd80642175f5dfe1c25a65963ff17241510969d39c5c24072ed7bade81` | `scripts/startup/fork_camera_bookmarks.py` |
| `0040-explicit-bone-contact-position-bake.patch` | `b76e00235d9719502b54ffbad5f1620a2565d02949a1b0b8c541d87d5fe79d46` | `scripts/startup/fork_foot_lock.py` |
| `0041-numerical-animation-take-comparison.patch` | `594cc710b22e2852cddb14ec5d8d4343e9ee76702f1ca48ee415cae274987df1` | `scripts/startup/fork_take_compare.py` |
| `0042-evaluated-spatial-camera-transition.patch` | `9d9c35c13153e51e2f598483a1064e18837db105377f802b8cb52159ebcf3af1` | `scripts/startup/fork_camera_transition.py` |
| `0043-native-ctrl-y-redo-shortcut.patch` | `ac24d01e81f6f4d00cf3e89e8030445820d5a09f0b8db1d143ab4a27bee1bbcf` | `scripts/presets/keyconfig/keymap_data/blender_default.py` |
| `0044-real-save-header-redraw-and-cancel-result.patch` | `c8239cdc50e0daac5fc692fb659962e0df3860e92e601f7241eb6340c01e5543` | `scripts/startup/bl_ui/space_topbar.py` |
| `0045-first-save-dialog-and-header-cache-lifecycle.patch` | `a5a756407a3b9bac139f43b5665a13b57db8ec59db095c2ed70841995fe8537c` | `scripts/startup/bl_ui/space_topbar.py` |
| `0046-save-redraw-preserves-subframe.patch` | `86452f9c81a37d43268f9534a7292978e2150caae0d09f800df4dceec11fcfc9` | `scripts/startup/bl_ui/space_topbar.py` |
| `0047-diagnostic-thumbnail-sample-state-restoration.patch` | `c0e695c404e2067a1fafb21f92f7b0f5a0300cadf119621ea600596c3bd9ea80` | `scripts/startup/fork_features.py` |
| `0048-bake-source-action-retention-and-sample-time.patch` | `bec3546b824a5d7a7d7dd702e1b5adea4d6f612f26243635128d321ddf7bf8c3` | `scripts/startup/fork_motion_tools.py` |
| `0049-exact-background-render-engine-no-fallback.patch` | `c15721e7ef887cbe50d561cc8b4249472eb1943284bb64d014fec5527070fe11` | `scripts/startup/fork_render_queue.py` |
| `0050-exact-asset-tag-editing.patch` | `deda3e315cac66590170611fdfe8cdadab62982ff02ed80b1a2bc46703f20052` | `scripts/startup/fork_assets.py` |
| `0051-declared-udim-and-packed-tile-completeness.patch` | `b3fefebd96032a2fdfe42d893eec038dd802e39d356a565d8ac1e6caeff4ee1c` | `scripts/startup/fork_dependencies.py` |
| `0052-sampling-and-bake-manual-camera-restoration.patch` | `318dcc3d22b3b229f076cf824433a716fb505db1e6955774ec8269847816b08a` | `scripts/startup/fork_take_compare.py`, `scripts/startup/fork_foot_lock.py`, `scripts/startup/fork_retarget.py`, `scripts/startup/fork_onion_skin.py` |
| `0053-project-local-explicit-retarget-presets.patch` | `1d04239e7a42379863084068e2280fdad46bf5cbd40c3a94a2f0adf43567996f` | `scripts/startup/fork_retarget.py` |
| `0054-explicit-viewport-onion-wire-color-setting.patch` | `0c788aa273982de9298ac604651fbc4f0aa239b0d9105cc1f55884385da744b3` | `scripts/startup/fork_onion_skin.py` |
| `0055-cinematic-timeline-inspector-without-object.patch` | `5cbf3a0d3f36d6d568118e84787c3a00098c8bcd6fd392265441b4cd68833d0e` | `scripts/startup/fork_inspector.py` |
| `0056-render-worker-disables-embedded-script-autoexec.patch` | `9b4d9b73e5781f1d13fdd83ed78c6c7b634b9d4aa0e739fc2f0dae3d235ac820` | `scripts/startup/fork_render_queue.py` |
| `0057-explicit-native-action-batch-libraries.patch` | `a18716e6de1d60d9c80e2cbd060fed0ff96b448979b1333236f3637de760ec52` | `scripts/startup/fork_action_library.py` |
| `0058-shot-manager-excludes-ordinary-event-markers.patch` | `74f882e1c7c53283887903ddb50c84db76491943a86ed079dda450cdec437e16` | `scripts/startup/fork_features.py` |
| `0059-consistent-native-and-explicit-shot-bounds.patch` | `f0dc8c7dc7d8c31a12f6edfc18b864ecba0b0e2c148fb52418c2ef15f9da3132` | `scripts/startup/fork_features.py`, `scripts/startup/fork_render_queue.py` |
| `0060-sequence-hierarchy-native-shot-classification.patch` | `f1d6970179cf8b8d748ba60e7473eb87d2d842b8a12f8c19e4cf4a9d0e8794ae` | `scripts/startup/fork_hierarchy.py` |
| `0061-unified-left-hierarchy-core.patch` | `be519397dc1b81ba183d43a4e7661fdfc48ef4ed1aeab84812339109e1eaa64d` | `scripts/startup/fork_unified_hierarchy.py` |
| `0062-unified-hierarchy-multiselect-visibility.patch` | `1f7462fbeceddbf16cad71ce60e97aa58e87321c0a95042b1a1d861f7908f2fb` | `scripts/startup/fork_unified_hierarchy.py` |
| `0063-native-asset-browser-drop-guidance.patch` | `ba6c5dbfea10036495fee29fcd5ad2ee8a406f11116577a9cde471c3b4b946b5` | `scripts/startup/fork_unified_hierarchy.py` |
| `0064-safe-asset-replacement-from-hierarchy.patch` | `5ba2227499db5cbf28a6cbbff7ce5fcc360deddfb20d6d943ee4915579577164` | `scripts/startup/fork_unified_hierarchy.py` |
| `0065-unified-hierarchy-version-marker.patch` | `e6cfeea118cb2b9b488f85609ca47282232ab4fc983aa0c468f3c80c730cde7c` | `scripts/startup/fork_unified_hierarchy.py` |
| `0066-unified-hierarchy-shift-multiselect.patch` | `f5d1ae3a521a4f42d338aa7f35a51266793aba4f0e7c7077dad7c80ffbe49121` | `scripts/startup/fork_unified_hierarchy.py` |
| `0067-unified-hierarchy-panel-region.patch` | `34b4150118f4cf171100268fea0071fc509ebae0dfda7ee2d682e26e9812a53a` | `scripts/startup/fork_unified_hierarchy.py` |
| `0068-unified-hierarchy-marker-identity.patch` | `d551eef47d259b540307c0ad48925ce265fb6a175abc1f0ed7570de43695d6ac` | `scripts/startup/fork_unified_hierarchy.py` |
| `0069-retarget-source-view-layer-guard.patch` | `0270009b5b8e8f239b90e7dccdf7110084dbbba1aaf416a4b077767a4805ae52` | `scripts/startup/fork_retarget.py` |

## Unique modified source files

- `intern/cycles/util/profiling.cpp`: 0017-cycles-explicit-chrono.patch
- `scripts/presets/keyconfig/keymap_data/blender_default.py`: 0005-ctrl-s-fork-save.patch, 0043-native-ctrl-y-redo-shortcut.patch
- `scripts/startup/bl_ui/space_topbar.py`: 0002-topbar-save-status.patch, 0004-save-status-states.patch, 0006-header-app-identity.patch, 0008-save-colors-exact.patch, 0009-save-reset-redraw.patch, 0010-revert-redraw-context.patch, 0012-topbar-saving-state.patch, 0014-save-state-repaint-notifier.patch, 0015-save-single-redraw.patch, 0044-real-save-header-redraw-and-cancel-result.patch, 0045-first-save-dialog-and-header-cache-lifecycle.patch, 0046-save-redraw-preserves-subframe.patch
- `scripts/startup/fork_action_library.py`: 0023-native-shared-action-libraries.patch, 0057-explicit-native-action-batch-libraries.patch
- `scripts/startup/fork_animation_tracks.py`: 0031-native-object-and-face-track-controls.patch
- `scripts/startup/fork_asset_replace.py`: 0029-safe-native-asset-data-replacement.patch
- `scripts/startup/fork_assets.py`: 0027-native-shared-project-asset-browser.patch, 0050-exact-asset-tag-editing.patch
- `scripts/startup/fork_bookmarks.py`: 0036-scene-frame-bookmarks.patch
- `scripts/startup/fork_camera_bookmarks.py`: 0039-independent-camera-view-bookmarks.patch
- `scripts/startup/fork_camera_transition.py`: 0042-evaluated-spatial-camera-transition.patch
- `scripts/startup/fork_dependencies.py`: 0025-readonly-native-file-dependency-report.patch, 0051-declared-udim-and-packed-tile-completeness.patch
- `scripts/startup/fork_diagnostic_fixes.py`: 0038-cinematic-diagnostics-marker-media-range-corrections.patch
- `scripts/startup/fork_face_poses.py`: 0032-project-facial-pose-library.patch
- `scripts/startup/fork_features.py`: 0013-fork-features-diagnostics-shotmanager.patch, 0016-shot-metadata-thumbnails-motion.patch, 0047-diagnostic-thumbnail-sample-state-restoration.patch, 0058-shot-manager-excludes-ordinary-event-markers.patch, 0059-consistent-native-and-explicit-shot-bounds.patch
- `scripts/startup/fork_foot_lock.py`: 0040-explicit-bone-contact-position-bake.patch, 0052-sampling-and-bake-manual-camera-restoration.patch
- `scripts/startup/fork_hierarchy.py`: 0028-explicit-native-scene-sequence-hierarchy.patch, 0060-sequence-hierarchy-native-shot-classification.patch
- `scripts/startup/fork_inspector.py`: 0019-contextual-inspector.patch, 0055-cinematic-timeline-inspector-without-object.patch
- `scripts/startup/fork_layouts.py`: 0018-layout-backup-stock-fallback.patch
- `scripts/startup/fork_motion_tools.py`: 0026-native-motion-trails-bake-curve-access.patch, 0048-bake-source-action-retention-and-sample-time.patch
- `scripts/startup/fork_onion_skin.py`: 0030-evaluated-mesh-onion-snapshots.patch, 0052-sampling-and-bake-manual-camera-restoration.patch, 0054-explicit-viewport-onion-wire-color-setting.patch
- `scripts/startup/fork_phoneme_keys.py`: 0034-explicit-timed-phoneme-shape-import.patch
- `scripts/startup/fork_pose_library.py`: 0024-project-pose-save-search-compare.patch
- `scripts/startup/fork_project_package.py`: 0033-safe-separate-packed-project-copy.patch
- `scripts/startup/fork_projects.py`: 0022-local-project-favourites-and-versions.patch
- `scripts/startup/fork_render_queue.py`: 0021-background-image-render-queue.patch, 0049-exact-background-render-engine-no-fallback.patch, 0056-render-worker-disables-embedded-script-autoexec.patch, 0059-consistent-native-and-explicit-shot-bounds.patch
- `scripts/startup/fork_retarget.py`: 0037-explicit-world-rotation-retarget-bake.patch, 0052-sampling-and-bake-manual-camera-restoration.patch, 0053-project-local-explicit-retarget-presets.patch, 0069-retarget-source-view-layer-guard.patch
- `scripts/startup/fork_take_compare.py`: 0041-numerical-animation-take-comparison.patch, 0052-sampling-and-bake-manual-camera-restoration.patch
- `scripts/startup/fork_timeline.py`: 0020-native-timeline-editor-switch.patch
- `scripts/startup/fork_track_copy.py`: 0035-safe-whole-native-action-track-copy.patch
- `scripts/startup/fork_unified_hierarchy.py`: 0061-unified-left-hierarchy-core.patch, 0062-unified-hierarchy-multiselect-visibility.patch, 0063-native-asset-browser-drop-guidance.patch, 0064-safe-asset-replacement-from-hierarchy.patch, 0065-unified-hierarchy-version-marker.patch, 0066-unified-hierarchy-shift-multiselect.patch, 0067-unified-hierarchy-panel-region.patch, 0068-unified-hierarchy-marker-identity.patch
- `source/blender/editors/include/UI_interface_c.hh`: 0007-green-orange-alerts.patch, 0011-blue-alert-saving-state.patch
- `source/blender/editors/interface/interface_layout.cc`: 0007-green-orange-alerts.patch, 0011-blue-alert-saving-state.patch
- `source/blender/editors/interface/interface_widgets.cc`: 0007-green-orange-alerts.patch, 0011-blue-alert-saving-state.patch
- `source/blender/makesrna/intern/rna_ui.cc`: 0007-green-orange-alerts.patch, 0011-blue-alert-saving-state.patch
- `source/blender/windowmanager/intern/wm_window.cc`: 0003-window-title.patch

## Binary assets

- `fork-assets/startup.blend`
- `fork-assets/layout-templates/fork-workspaces.blend`
- `fork-assets/layout-templates/stock-workspaces.blend`
- `fork-assets/shot_animation2.png`
- `fork-assets/shot_cinematics2.png`
- `fork-assets/wireframe-proof-animation.png`
- `fork-assets/wireframe-proof-cinematics.png`

Installer configuration and acceptance/build scripts are separate repository files. This manifest does not claim binary identity or upstream API compatibility.
