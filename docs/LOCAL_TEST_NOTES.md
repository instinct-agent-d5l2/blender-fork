# Current local evidence and limits

Full Windows regression for source c4fc834 passed:
https://github.com/instinct-agent-d5l2/blender-fork/actions/runs/43242778425

This is before save redraw patch0044. Private-runner dispatches are held while account billing protections remain unverified. A signed-out GitHub billing page and an access-token API404 are not proof of a free plan, missing payment method, zero budget or included minutes.

## Save header0044

Actual local display capture inside a real save_pre callback shows blue SAVING. After an actual write it shows green SAVED. A missing-directory write failure shows red SAVE !. An actual header-button click also displays the full file-write error popup. The original global-header redraw was one state behind;0044 tags the actual drawn header area and repeats the result redraw after event completion.

The Linux display probe uses ImageMagick screen capture. Blender's own render-buffer screenshot returned blank pixels in this environment and was rejected as evidence. The real file save/failure and delayed-success-reset guard also pass in background tests. Windows0044 acceptance is pending, not passed.

## Header playback

Actual local header PLAY click advances from frame12 through27. Actual STOP click ends playback and restores12. No playback implementation change was needed. On this low-FPS desktop, instantaneous injected clicks were inconclusive; mouse-down/up with time for event processing works. The desktop probe writes its complete state sequence to playback.json. Windows interactive playback acceptance remains open.

## Local regression after0044

Startup Python modules were aligned directly to the current private patch contents, then19 of20 selected suites passed. The Inspector suite reaches real sound-strip creation and is blocked by the local Linux lite runtime's missing Audaspace. It is not counted as a pass or silently skipped.

An initial Timeline filter failure came from stale local module files. After alignment, the unmodified current-source Timeline suite passes. This is not a new product-fix claim.

These source-only results do not widen the f770f2e downloadable package result. Physical Windows10, full artistic production workflows, device audio sync and the150MB target remain open.

## First save and header lifecycle0045

Fresh-project SAVE now opens the native Save As browser rather than failing on an empty filepath. Actual desktop dialog inspected. Cancelling the dialog does not write a file. The first-save dialog's full save/cancel sequence and its transient colors are not yet accepted.

Factory reset exposed a stale global-header RNA reference in0044. Persistent load_pre and factory-startup handlers now clear the cache before old references can be reused; redraw also filters against live windows. Three consecutive factory resets followed by actual saves pass on the desktop without the earlier crash. Blue/green/red real-save display regression still passes. No broad multi-window lifecycle claim. Windows0044/0045 is pending.

First-save follow-up: the actual header SAVE -> Cancel -> SAVE -> choose path/name -> Save As flow now passes and writes the intended first-save.blend. The test transport had appended the words keyReturn to the filename because xdotool type consumes following arguments; splitting typing and key commands fixed the test. No additional product patch was needed after0045. The native saved-file report and resulting desktop were inspected. First-save transient blue/green states remain unaccepted.

## Fractional-frame save0046

The redraw notifier reset subframe to0. A real animated-object probe showed a save at frame3.5 changing frame time to3.0 and evaluated X from2.5 to2.0.0046 passes the existing scene.frame_subframe when issuing the redraw notifier. The exact time and evaluated position now remain unchanged; a separate .blend reopen verifies frame7.25 persisted. Existing-file save success/failure, lifecycle guards and19 selected local regression suites pass afterward; Inspector audio remains blocked by missing local Audaspace. Windows0044-0046 is pending.

## Diagnostics and thumbnails0047

Motion sampling and shot-thumbnail capture also dropped fractional time during restoration. Thumbnail restoration could let camera markers replace a manually chosen active camera.0047 restores subframe and restores the original camera after frame evaluation. Actual local thumbnail render succeeds and returns frame17.25, the chosen camera and render settings unchanged. A controlled render failure restores the same state. Evaluated object motion is unchanged after diagnostics sampling. Windows0047 remains pending. Older f770f2e feature code has these restoration omissions; users should sample/capture on whole frames and check the active camera until an updated package is accepted.

## Native bake retention0048

The native Bake Evaluated Motion wrapper left the source Action with0users and no fake user, so saving/reopening could remove the original. It also lost subframe.0048 retains source Actions with fake user after successful baking and restores exact sample time/camera. Object motion is compared at actual evaluated frames; original key data and retained-source save/reopen pass locally. Pose-mode bake also preserves the original Action and fractional sample time. Constraints and NLA remain intentionally, so their influence still needs review; this is not a general constraint/contact solver. Windows0048 is pending. The earlier0026 wrapper is in the f770f2e download, so keep a separate project version before using Bake until updated acceptance/delivery.

## Full official engine and genuine character reference

An existing official Blender4.2.23 Linux runtime (hash d0cbe84903e8) runs current Python-only layers with working audio, Cycles, codecs and physics.35 of36 selected suites passed initially. Render queue was the exception: the child process lacked Cycles preferences and silently fell back to Eevee.0049 stores/sets the exact engine, enables built-in Cycles explicitly if needed, and fails on unavailable engines instead of substituting one. Queue tests now pass pause/resume/cancel/retry, exact Cycles progress and unavailable-engine refusal without output. This makes36 selected full-engine suites pass across the runs, not a fresh compiled-fork/Windows acceptance. Custom C++ UI flags and save-header tests are separate.

Real character source: https://studio.blender.org/characters/rain/v3/ . Official64.4MB download, CC-BY4.0. Credit: Rain Rig (CC) Blender Foundation | studio.blender.org . Rig is used locally as an external test fixture only and is not bundled. Embedded cloudrig.py/rain_shading.py stayed disabled. The reference pose, changed head/jaw/eye controls, then saved-pose apply were rendered with actual Cycles. Evaluated head vertex movement reached0.046430306 units, then returned exactly0from the reference. All three renders were visually inspected side by side. This accepts a genuine-character pose workflow, not artistic production, custom rig UI or speech lip-sync.

## Native asset exact tag editing and extended real-rig libraries

0050 fills the missing native tag removal path. Edit Tags on each asset accepts one exact native tag name, including a literal comma, with Add or Remove. It preserves category/favourite tags through their own controls, rejects empty/missing/reserved names before mutation, and refuses linked/override data or ambiguous same-name local/linked IDs. Local full-engine test verifies deduplication, exact removal, other metadata preservation, fresh-process reopen and linked/ambiguous refusal. Desktop dialog was visually inspected and an actual mouse click removed only the requested tag.36 existing full-engine suites were rerun after this change and passed; asset-tag test also passed. Windows dispatch remains held, and the phone package is unchanged.

The real Rain fixture also passed Action-only export/import with head/jaw/eye motion evaluated at frames1,5,9,13,17. All imported-action evaluated head vertices matched exactly, with no added objects/scenes. Fresh-process reopen retained the imported Action and project pose, each with zero geometric error. This does not imply arbitrary rig portability or automatic retargeting. Reusable fixture: tools/verify_real_rain_library.py. Rain source, credit and disabled embedded scripts remain as above.

A first linked-data test incorrectly tried linking the current project back into itself. Official Blender4.2.23 crashed on the self-link; the fixture was corrected to export a separate library before linking. This is not counted as a passing self-link case.

## Declared tiled textures and genuine rig offline packaging

0051 fixes the conservative blanket refusal of UDIM images: native declared tile numbers are checked individually against exact UDIM/UVTILE paths or nonempty packed tile records. All declared tiles must be embedded for PACKED. Missing declared tiles are MISSING even when other tile files exist. Partial embedding plus available exact external tiles is FOUND, not PACKED. No claim about undeclared UV coverage. Multiview and unknown token forms stay UNVERIFIED, as do image sequences.

The real Rain rig's two declared three-tile UDIM images now pass preflight. A separate66,135,462-byte packed project was created while original hash/path/dirty state and unpacked image state stayed unchanged. All17 native image records, including both complete UDIM sets, passed packed checks. Moved the entire external texture directory aside temporarily, opened the packed project with embedded scripts disabled and rendered the real character in Cycles. The external directory was restored in a finally block. Render compared visually side by side to the prior genuine pose reference: the textured head/hair/eyes and clothing remain present. No claim about unknown script/add-on dependencies, arbitrary caches or file types. Rig assets remain local only.

36 existing selected official-full-Linux/current-Python suites rerun after0051 passed, plus exact-asset-tag and new UDIM tests. This is38 regression suites, not a Windows or custom C++ UI acceptance. Windows0044 onward remains held and current phone package unchanged.

## Manual camera retention in other samplers

0052 fixes the same marker-evaluation camera side effect in take comparison, chosen-bone position bake, retarget bake and onion snapshots. All four were reproduced before the fix with a manually selected camera differing from the marker-bound camera. Each now restores the original camera after final frame evaluation. The wrapper test runs their existing behavior suites with camera markers added only around each tool call; ten success/refusal calls pass, preserving exact time and camera.38 existing full-engine suites rerun after0052 passed, plus these four isolated wrapper runs. This does not widen the supported rig/motion semantics.

A genuine Rain selected head/jaw/eye bake also passed at five sampled frames with maximum evaluated head vertex error0.000000859 world units. Original source Action retained, exact7.25 time and active camera preserved. Native constraints remain as stated in the dialog; this narrow success is not general constraint/IK bake acceptance.

Current phone package includes onion capture before the camera restoration fix. Check its active camera after onion capture. Other newly fixed sampler tools were added later and are not in that package. Windows0044 onward stays unverified and no updated package uploaded.

## Project-local explicit retarget mapping presets

0053 fills the missing named-preset part of the retarget brief. Save Bone-Map CSV as Preset validates chosen source and active target armature bone names, then stores1-200 explicit pairs in the scene. Saving does not bake or replace animation. Preset overwrite needs Replace. Reuse prompts for source, active clean target, range and root-location choice, then calls the existing guarded world-rotation bake. Exact bone-name matching is required, no inferred mapping, IK, contact or scale solve. Project-local only, not an exported portable preset catalog.

Synthetic different-length rigs passed valid save with no animation/object/time changes, duplicate/empty/missing/overwrite guards, fresh-process reopen after CSV deletion, existing-target-action refusal, then exact named preset bake motion. Desktop dialog visually inspected. Two early automated clicks did not execute the operator. A subsequent desktop run used mouse focus plus Return confirmation, created the separate baked Action, and passed the timer result check. The resulting desktop pixels were inspected: dialog closed, new Action visible in Inspector and native completion notice present. Mouse-only confirmation remains unaccepted; keyboard-confirmed desktop execution passes.39 selected full-engine Linux suites (including new preset test), plus four isolated camera-state wrapper runs, passed after0053. Still not Windows0044+ or phone-package acceptance.

Real Rain NLA whole-track copy also passed. Source motion survives a muted copy exactly at five frames. Explicit copy activation matches evaluated head geometry exactly. Editing independent copied Action moved geometry0.023244 units without changing original keys. Fresh-process reopen source/copy activation passes. All five pre-existing stashed Actions were retained. Source and credit remain the official Rain CC-BY4.0 fixture above; no embedded scripts or rig bundling.

## Genuine constrained source rig to a clean explicit target

Named retarget preset tested against the real Rain source rig's evaluated FK-Head/MSTR-Jaw/TGT-Eyes rotations and a separate clean three-bone target with different lengths and object rotation. All15 sampled quaternion comparisons across five frames reported zero angle difference at the API's precision. Fresh-process reopen preserved the baked target rotations and preset. Source Action identity/keys and all source bone constraint names/types/influences stayed unchanged; target lengths, selection, Object Mode, exact7.25 time and manually chosen camera were preserved through bake. Temporary target constraints were removed.

This is a real evaluated source feeding an intentionally simple target. It does not establish character-to-character retargeting, translation/proportion matching, deformation quality, IK/contact solving or full Rain rig control compatibility. No bundled rig or embedded scripts. Repeatable external fixture: tools/verify_real_rain_retarget.py, official source and attribution as above.

## Genuine Rain evaluated head onion snapshots

Real rig head capture at5.25 and13.25 from9.25 matched independently evaluated deformed head vertices exactly, including transforms. Source mesh identity/vertices and rig Action identity/keys unchanged, manual camera/selection/time retained. Fresh-process reopen preserves actual ghost geometry, render exclusion, selection lock and wire display. Cleanup keeps source rig/head and an unrelated user item in the snapshot collection. Reusable external fixture tools/verify_real_rain_onion.py.

Actual desktop pixels were inspected. Both evaluated head wire meshes appear over the genuine character. At this mesh density the wire overlay is busy and the viewport does not distinguish the intended per-object before/after colors. This is geometry/state acceptance, not polished ghost readability or artistic workflow acceptance. Rig source/license and disabled embedded scripts remain as above. No source-feature changes in this test-only update, so earlier regression results are not described as a new rerun.

## Explicit onion viewport wire colors

0054 exposes Blender's native Wire Colors setting in Mesh Onion Skins. Capture itself leaves shading untouched. Choosing Object enables existing before/after blue/orange colors for all wires in that viewport, not every viewport or a global preference. Choosing Theme restores theme wires. Actual real Rain desktop pixels show distinct blue/orange geometry after this explicit setting; dense overlapping meshes remain busy, so broad ghost readability is still partial.

39 existing full-engine Linux suites rerun after0054 passed, plus the per-viewport setting test (40 total selected suites). Existing geometric onion/source/time/camera tests remain included. No Windows0044+ acceptance or phone-package update.

## Cinematic timeline inspector independent of 3D objects

0055 adds Cinematic Timeline Inspector in native Scene properties. Unlike the original object Inspector, it works with no selected or existing 3D object. Selected active strip: native name/mute/lock/channel/start and visible range, plus sound volume/pan. Exactly one selected marker: name/frame/camera. Several selected markers request a single selection instead of editing an arbitrary marker. No event execution or new event schema, no unified mixed-domain timeline claim. Native Sequencer retains trims/other strip controls. Object Inspector remains available unchanged.

Actual desktop pixels inspected after scrolling to the panel: audio controls and event marker fields visible with an empty3D scene. Initial overly long labels were shortened after visual inspection. Native bindings and edits persist in fresh-process reopen test.41 selected full-engine Linux suites (40 existing plus timeline inspector) rerun after final labels passed. Windows0044 onward and current phone package remain unchanged.

## Genuine Rain background render queue

Real Rain character rendered through the actual background queue as two320x320 Cycles frames. Worker progress confirms the requested Cycles engine. Open project path, exact7.25 time, manually held camera and output setting unchanged. First produced frame was visually inspected and has the textured character, hair, eyes and clothing, not a blank or fixture render. Script execution stayed disabled in the parent. No claim about arbitrary script-dependent production rigs. Reusable external fixture tools/verify_real_rain_queue.py, source/credit as above. Tests/docs only: no feature changes or claimed new full regression run.

## Explicit child render script restriction

0056 puts --disable-autoexec before the snapshot path in the actual queue child command. Previously the parent test explicitly disabled embedded scripts, while the child relied on its preferences. This is a safety hardening change, not evidence that a malicious script ran. Worker still runs the tool's own explicit worker.py; project embedded scripts stay disabled. Script-dependent production rigs may differ and require review rather than automatic execution.

Launch-argument assertion and actual queue pause/resume/cancel/retry/engine tests pass. All41 selected full-engine Linux suites rerun passed after0056. Genuine Rain two-frame Cycles queue passed again, and first result pixels were inspected: textured character still present. No Windows0044+ or current phone-package acceptance.

## Explicit selected Action batch export

0057 exports checked local native Actions into one .blend library per Action plus an exact-name manifest. Choose an existing output directory,1-200 distinct Actions, new unique batch folder. Files are not replaced. Failure on a later Action removes only that new incomplete batch folder. Current project path/frame/active Action and object identities remain unchanged. This is native Action-library export, not FBX/glTF/BVH conversion, media packing or rig portability. Full animation-export brief stays partial.

Direct operator and helper tests passed exact selection, unique safe filenames, repeat export without overwrite, missing/duplicate/empty refusal, injected second-write rollback, and fresh-process Action keys. Actual scrollable checkbox dialog inspected. Automated checkbox/Return attempt did not execute, so end-to-end GUI confirmation remains unaccepted.42 selected full-engine Linux suites passed before the final local-name-only lookup tightening; dedicated batch test rerun afterward passes. No Windows0044+ or current phone update.

## Shot Manager scope0058

Shot Manager previously drew every timeline marker as a shot, including ordinary event/frame markers.0058 limits its editing controls to explicitly tagged shots and native camera cuts. A shot explicitly tagged but missing its camera remains visible for repair. Ordinary events stay in the project and timeline unchanged. This is a display-scope fix, not a unified scene/sequence hierarchy or event execution implementation.

A focused draw-scope assertion failed before the change and passes afterward, including exact marker-data non-mutation. Actual full Linux desktop pixels show the explicit missing-camera shot and native camera cut, while the event marker remains on the timeline but has no Shot Manager editing card.42 selected full-engine Linux suites rerun pass after the change, plus focused shot-scope, shot metadata and cinematic diagnostics checks. No Windows0044+ or new phone package acceptance. Source-only refinement; the downloadable package is unchanged.

Nov14 desktop acceptance corrections: waiting one second after simulated pointer movement before clicking fixes the prior false negative. Existing0057checkbox selection and mouse-only OK exports exactly the chosen Head turn Action; separate keyboard confirmation passes. Fresh opening the actual mouse-selected library shows one Action and no objects. Existing0053named retarget preset mouse-only OK also creates a separate baked Action. No product-code change was needed for those tests.

## Consistent native and explicit shot bounds0059

Shot Manager's inferred end previously skipped an explicitly tagged next shot when that shot had no camera. Display, reuse and template duration could then disagree with render-range selection. Queue shot selection also ignored untagged native camera cuts.0059 uses both native camera cuts and explicitly tagged shots as boundaries in both paths. Ordinary events are not boundaries. Explicit stored end values remain authoritative; a missing-camera shot still refuses rendering until repaired.

Focused assertions fail before each respective fix and pass afterward for display bounds, queue range, reuse, template duration, non-shot event retention, explicit override and fresh-process persistence. Actual desktop readout shows opening10-19 and missing-camera20-29 as ten frames each, followed by native cut30.45 existing selected full-engine Linux checks rerun pass after both changes, plus the new range/persistence check (46 total). No Windows0044+ or new portable package acceptance. CI remains held.

## Sequence hierarchy shot classification0060

The Sequence Hierarchy still called an untagged native camera cut an event, unlike Shot Manager and render-range selection.0060 groups camera-bound markers and explicitly tagged shots together. Explicit missing-camera shots remain shots; ordinary markers remain events. Focused test fails before and passes after for exact groups/order, filtered search, selection/frame jump and unchanged marker data. Actual desktop screenshot confirms three shots and the separate event. All46 selected local full-engine Linux checks from0059 rerun pass plus the new hierarchy test (47 total). Not a unified left-side hierarchy or mixed-domain timeline completion. No Windows/package update; CI held.
