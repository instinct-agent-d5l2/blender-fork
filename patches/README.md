# Fork patch plan (Blender v4.2.23 base)

The brief's UI is ~90% Python/scriptable. The fork needs only thin compiled changes;
most customization ships as data + Python inside the fork tree.

## Patch list (to be produced as .patch files against v4.2.23)
1. `0001-startup-workspaces.patch` — replace `release/datafiles/startup.blend` with the
   fork startup (Animation + Cinematics workspaces, simplified layouts). Built by
   `tools/build_workspaces.py` (verified on 4.2.23). Also add both workspaces to
   `release/datafiles/userdef/userdef_default_startup.c` template list only if we want
   them creatable from the + menu (optional).
2. `0002-topbar-save-status.patch` — DONE (2026-11-10): `scripts/startup/bl_ui/space_topbar.py`
   (Python, no C++ needed): prominent SAVE button in the topbar, red alert while
   `bpy.data.is_dirty`, calm depressed state when saved, plus `FORK_TOPBAR_SAVE`
   marker asserted by CI smoke. Honest limit: brief's 4-color states
   (orange/blue/green/red) are approximated by stock alert/depress theme states;
   true custom colors need blf/gpu drawing, not yet done.
3. `0003-window-title.patch` — DONE (2026-11-10): `source/blender/windowmanager/intern/wm_window.cc`
   appends " [Animation/Cinematics Fork]" after the version in the window title
   (app name stays Blender per brief). Verified by compile; headless CI cannot
   read the title bar.
4. `0004-splash.patch` — optional splash template `release/scripts/startup/bl_ui/
   space_splash.py`? (verify actual file at patch time; low priority).
5. Installer: `tools/installer/blender-fork.iss` (Inno Setup) — measure real size;
   brief target 150MB / max 200MB compressed. NEVER claim before measured (brief 10).

## Honesty rules (from brief 13)
- Build + test after each phase; record modified files; report exact results.
- Mock-ups are labeled mock-ups; only working builds get claimed.
