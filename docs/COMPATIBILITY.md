# Compatibility and acceptance limits

The target is Blender 4.2.23 LTS on Windows x64 with Animation and Cinematics workspaces sharing native Blender data. The full Windows build retains rendering engines, Python, audio, codecs and import/export functionality. Retention is not blanket acceptance of every feature, add-on, rig or file.

## Measured package

Source `f770f2e`, full package run: https://github.com/instinct-agent-d5l2/blender-fork/actions/runs/43226119614

| Item | Bytes |
| --- | ---: |
| Portable archive | 170431046 |
| Installer | 178919103 |
| Installed runtime | 660890570 |

26 scripts passed on fresh extraction and again after installation. Four linking-library hashes matched. Uninstall passed. Physical Windows 10, low-memory performance, user-device playback and clean-machine offline prerequisites have not been accepted. The 150 MB target is not met.

## Tested shapes, not universal promises

- Native evaluated skeletal/shape-key animation, IK samples, camera cuts, selected mesh import/export round trips, compositor pixels, actual H264/AAC encode/decode and embedded non-silent audio have narrow fixtures.
- Action libraries require matching bone/property names. A successful action import is not automatic retargeting.
- Project pose libraries use matching bone names and local transforms. Facial poses use matching relative shape-key names, with missing/range/mute/driver guards.
- Native asset metadata, thumbnails, favorites and library persistence have existing acceptance scripts. The unified hierarchy opens the native Asset Browser and documents native drop onto the 3D Viewport; it does not intercept internal drops or create a custom hierarchy drop target. Actual Windows GUI drag/drop, placement, and asset-kind coverage remain open.
- Safe asset replacement refuses unsupported rig/shape/modifier remaps. It is not a general asset remapping engine.
- Existing hierarchy and NLA sidebars expose real data. The shared Scene + Sequence panel is present in source patches 0061–0069, with native object/collection identity, role/search filtering, single-click selection and Shift-click multi-selection. The implementation uses the 3D View `UI` region (the right-hand N-panel), not the left Outliner or left toolbar. Linux background tests cover data/operator behavior; interactive placement, Shift-click gestures and native Asset Browser drag/drop remain unverified. It is not a mixed-domain multitrack editor.
- Onion skins are static evaluated-mesh wire snapshots. Recapture after edits. They are not live preview caching.
- Queue work uses saved scene snapshots and image sequences. Pause is between frames, not suspension of a frame already rendering. Queue state is session-local.
- Packed project copies cover supported native embedded media. Missing/unverified/unsupported known references are refused. Add-on/script/custom dependency completeness is not established.
- Diagnostic heuristics and read-only dependency checks do not prove contact intent, image/audio validity, artistic continuity or audio sync.

## Newer source not in the measured package

Layers 0034–0069 require their own run evidence and a later package before users can rely on them in a download. They include explicit phoneme timing import, same-owner Action-track copies, frame bookmarks, explicit retarget bake, diagnostic corrections, camera bookmarks and chosen-bone contact-position bake. Limits remain explicit in their controls and tests.

Explicit retargeting uses named bone maps and world rotations, optionally root world location. It does not solve rest offsets, proportions or contacts. Contact-position bake requires a clean pose-only rig copy and an explicit range; it is not general IK or foot solving. A successful synthetic test does not settle production-rig acceptance.

## Still required

Complete the remaining brief line by line. In particular: interactive GUI acceptance of the new unified hierarchy and native Asset Browser drag/drop, mixed-domain multitrack editing, broader asset-type placement/replacement, production rig and motion workflows, artistic dialogue/lip-sync/audio-sync review, rendered camera/lighting acceptance, user-device Windows 10 and performance, and a final full-source/full-package compatibility pass. The 0061–0069 source work is not yet in a measured Windows package. No overall completion or public release is claimed.

