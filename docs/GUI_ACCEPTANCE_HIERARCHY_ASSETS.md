# Interactive GUI acceptance: unified hierarchy and native Asset Browser

This protocol is deliberately separate from background Python acceptance. A background
Blender process cannot establish that a person can perform the native drag/drop gesture.

## Required build and evidence

- Blender fork built from the exact commit containing patches `0061`–`0069`.
- Windows x64 interactive build; record Blender version, commit SHA, Windows version,
  display resolution and input device.
- Start with a disposable copy of a project containing at least two mesh objects,
  one marked mesh asset, one marked material asset, one camera shot marker, one
  ordinary event marker, and one sequence strip.
- Capture unedited screenshots or a screen recording. Preserve the project before
  and after each test. Do not use screenshots as proof of background tests.

## A. Current hierarchy panel placement

1. Open the Animation workspace. In the 3D Viewport, open the right-hand **N-panel**
   and select the **Hierarchy** tab. Confirm the panel title is **Scene + Sequence**.
   This is the current implementation location; it is not the left Outliner or left toolbar.
   If the requirement strictly means a left-side hierarchy, record this as NOT ACCEPTED.
2. Search for one known object. Confirm unrelated objects disappear; clear search
   and confirm they return.
3. Click one object row control (ordinary click). Confirm the native Outliner and viewport
   reflect that same object selection.
4. Hold Shift and click a second object row control. Confirm both native objects remain selected.
5. Hide one object using its eye control. Confirm it becomes hidden in the viewport;
   reveal it and confirm it returns.
6. Change the Role filter. Confirm explicitly classified objects are filtered and
   unclassified objects appear under **All roles**.
7. Repeat steps 1–6 in the Cinematics workspace. The same native object identity
   and selection must be used; no duplicate hierarchy objects may be created.

## B. Shared sequence hierarchy

1. In the Scene + Sequence N-panel, locate one explicit shot, one ordinary event marker and one
   sequence strip.
2. Click each item normally. Confirm the native timeline/Sequencer selection and current
   frame update to the corresponding item.
3. Hold Shift and click a second marker row control. Confirm both remain selected.
4. Confirm ordinary event markers are not presented as shots.
5. Repeat in Animation and Cinematics where the relevant editors are available.

## C. Native Asset Browser drag/drop

1. In either workspace, press **Open Native Asset Browser**.
2. Confirm Blender's native Asset Browser opens and shows the Local asset library.
3. Drag a marked mesh object asset from the Asset Browser and drop it directly into
   the 3D Viewport. Do not drop it onto the custom hierarchy panel; the panel is
   intentionally not a drop target.
4. Confirm Blender creates the native placed object/instance according to Blender's
   normal Asset Browser behavior. Confirm it appears in the native Outliner and in
   the unified hierarchy after refreshing/searching.
5. Repeat with a material asset on a compatible mesh target. Confirm Blender's
   native material-drop behavior and inspect the resulting material assignment.
6. Save the project, close Blender, reopen it, and confirm placed data and asset
   assignments persist.
7. Record any asset kinds that cannot be dropped or whose native behavior differs.
   Do not infer support for all asset kinds from the mesh/material examples.

## D. Safe replacement controls

1. Select an editable, unrigged mesh target and use the hierarchy's Safe replacement
   section to replace its mesh data with a marked mesh asset.
2. Confirm object identity, transform, parent and object-level animation remain.
3. Attempt replacement on a rigged/modified/shape-key mesh. Confirm the operation
   refuses and leaves the target unchanged.
4. Test material, world and collection-instance replacement only on disposable
   fixtures that meet the operator's documented preconditions.
5. Undo and redo successful operations. Confirm both states are correct.

## Evidence record

Record each step as `PASS`, `FAIL` or `NOT RUN`; include the exact build commit,
Blender version, Windows version, project fixture, screenshot/video filename and
notes. A failed or unrun step must not be reported as a pass.

**Scope limitation:** this protocol verifies native drop onto the 3D Viewport. It
does not claim that Blender 4.2 Python can intercept internal Asset Browser drops,
nor that assets can be dropped onto the custom hierarchy list.
