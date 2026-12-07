# Feature layer test scope, 11 November 2026

Patch 0016 extends the existing marker-backed Shot Manager, without replacing
Blender data or duplicating objects/scenes.

Verified locally with official Blender 4.2.23:
- Names, start/end/duration, descriptions, notes, continuity and transition notes.
- Reuse at current frame and project-local templates preserve duration/camera.
- Metadata/templates save and reopen in ordinary .blend files.
- Camera thumbnails render at shot start, pack in .blend, and survive reopening.
- Capture restores frame, camera, output settings and sequencer switch, including
  failure cleanup. The thumbnail bypasses VSE output so it shows the camera.
- Native Gamma Cross transition joins two already-overlapping visual strips.
  Test renders a mixed red/blue frame; camera markers themselves remain cuts.
- Object and pose-bone constraint targets and stale animation paths are checked.
  Solver constraints without a generic target property are not falsely rejected.
- Ground/contact thresholds flag candidate horizontal foot movement; large
  frame-to-frame reversals flag candidate jitter. Explicit test covers candidate
  counts, threshold rejection, reversed ranges, frame/camera restoration.
- The sidebar preview is generated outside panel draw because Blender disallows
  writing preview datablocks while drawing. Actual sidebar pixels inspected.
- CHECK header callback is reattached after project load, without duplicates.

Not established by these tests:
- Artistic foot-contact intent or automatic recognition of every foot bone.
- Automatic audio-sync drift or dropped-playback-frame detection.
- Templates shared across projects, animated camera blending from markers,
  interactive workflow certification, or physical Windows 10 behavior.
- Final installer size or the 150/200 MB goal.

Run the isolated tests with --factory-startup --python-exit-code 1:
- tools/verify_shots.py for metadata, round trip and motion candidate checks.
- tools/verify_thumbnails.py on a full build for packed previews and native dissolve.

Primary implementation reference: supplied Complete Development Brief,
Shot Management and Animation/Cinematic Diagnostics sections. Underlying
systems: Blender 4.2.23 native TimelineMarker custom properties, images,
sequence effects and dependency-graph evaluated transforms. No external UI
implementation copied.

Installer comparison stage:
- Full Windows/Inno tests run in CI, not yet accepted as complete.
- Alternate NSIS script compiled with makensis 3.08 against a small filename/path
  fixture locally. This verifies script syntax only, not installer reliability.
- Exact-file uninstall manifest preserves unknown files; a Windows probe checks
  this after installing to a path with spaces.
- Both full package sizes and install/runtime/uninstall evidence must come from
  the Windows job before comparing size or calling either installer ready.
- NSIS command-line reference read: https://nsis.sourceforge.io/Docs/Chapter3.html
