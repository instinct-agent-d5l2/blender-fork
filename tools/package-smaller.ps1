$ErrorActionPreference = 'Stop'
$root = (Resolve-Path install).Path
# Keep developer linking support too: the brief preserves Python extensibility.
$requiredLibraries = @('blender_cpu_check.lib','BlendThumb.lib','4.2/python/lib/site-packages/numpy/core/lib/npymath.lib','4.2/python/lib/site-packages/numpy/random/lib/npyrandom.lib')
$libraryHashes = @{}
$acceptanceScripts = @(
  'verify_action_batch.py',
  'verify_action_library.py',
  'verify_animation_editing.py',
  'verify_animation_tracks.py',
  'verify_asset_replace.py',
  'verify_asset_tags.py',
  'verify_assets.py',
  'verify_av_timing.py',
  'verify_bake_retention.py',
  'verify_bookmarks.py',
  'verify_camera_bookmarks.py',
  'verify_camera_controls.py',
  'verify_camera_transition.py',
  'verify_cinematic_diagnostics.py',
  'verify_clipboard.py',
  'verify_dependencies.py',
  'verify_dof_render.py',
  'verify_face_poses.py',
  'verify_foot_lock.py',
  'verify_hierarchy.py',
  'verify_inspector.py',
  'verify_layouts.py',
  'verify_mocap.py',
  'verify_motion_tools.py',
  'verify_onion_skin.py',
  'verify_onion_wire_colors.py',
  'verify_phoneme_keys.py',
  'verify_pose_library.py',
  'verify_project_package.py',
  'verify_projects.py',
  'verify_redo_keymap.py',
  'verify_render_queue.py',
  'verify_retarget.py',
  'verify_retarget_presets.py',
  'verify_runtime.py',
  'verify_sample_state.py',
  'verify_save_state.py',
  'verify_sequence_editing.py',
  'verify_sequence_hierarchy_shots.py',
  'verify_shot_manager_scope.py',
  'verify_shot_range_consistency.py',
  'verify_shots.py',
  'verify_take_compare.py',
  'verify_thumbnails.py',
  'verify_timeline.py',
  'verify_timeline_inspector.py',
  'verify_track_copy.py',
  'verify_track_editing.py',
  'verify_udim_dependencies.py',
  'verify_unified_hierarchy.py',
  'verify_video.py',
  'verify_workflows.py'
)
$externalFixtureTests = @(
  'verify_real_rain_bake.py','verify_real_rain_library.py','verify_real_rain_onion.py',
  'verify_real_rain_package.py','verify_real_rain_pose.py','verify_real_rain_queue.py',
  'verify_real_rain_retarget.py','verify_real_rain_tracks.py'
)
$interactiveLinuxTests = @(
  'verify_first_save_ui_linux.py','verify_playback_ui_linux.py',
  'verify_save_lifecycle_ui_linux.py','verify_save_ui_linux.py'
)
$actualVerifyScripts = @(Get-ChildItem tools/verify_*.py | ForEach-Object { $_.Name } | Sort-Object)
$classifiedVerifyScripts = @(($acceptanceScripts + 'verify_sampler_camera_state.py' + $externalFixtureTests + $interactiveLinuxTests) | Sort-Object)
$inventoryDiff = @(Compare-Object $actualVerifyScripts $classifiedVerifyScripts)
if ($inventoryDiff.Count) { throw "Verification script classification mismatch: $($inventoryDiff | Out-String)" }

function Invoke-AcceptanceSuite([string]$BlenderPath, [string]$Phase) {
  foreach ($script in $acceptanceScripts) {
    $log = Join-Path 'evidence' "$Phase-$script.log"
    & $BlenderPath -b --factory-startup --python-exit-code 1 --python "tools/$script" *> $log
    if ($LASTEXITCODE -ne 0) { throw "$Phase acceptance failed: $script (see $log)" }
    Write-Host "RESULT phase=$Phase script=$script passes=1 fails=0"
  }
  foreach ($module in @('fork_take_compare','fork_foot_lock','fork_retarget','fork_onion_skin')) {
    $log = Join-Path 'evidence' "$Phase-sampler-$module.log"
    & $BlenderPath -b --factory-startup --python-exit-code 1 --python tools/verify_sampler_camera_state.py -- $module *> $log
    if ($LASTEXITCODE -ne 0) { throw "$Phase sampler-state acceptance failed: $module (see $log)" }
    Write-Host "RESULT phase=$Phase script=verify_sampler_camera_state.py module=$module passes=1 fails=0"
  }
  foreach ($script in $externalFixtureTests) { Write-Host "NOT RUN (external Rain v3.2 fixture not supplied): $script"; Add-Content evidence/not-run.txt "External Rain fixture not supplied: $script" }
  foreach ($script in $interactiveLinuxTests) { Write-Host "NOT RUN (Linux GUI/manual): $script"; Add-Content evidence/not-run.txt "Linux GUI/manual: $script" }
}
foreach ($relative in $requiredLibraries) {
  $path = Join-Path $root $relative
  if (!(Test-Path $path)) {throw "Required linking library missing: $relative"}
  $libraryHashes[$relative] = (Get-FileHash $path -Algorithm SHA256).Hash
}
$before = (Get-ChildItem $root -File -Recurse | Measure-Object Length -Sum).Sum
# Only development/debug/cache payload. Keep all engines, codecs, add-ons,
# Python runtime, package manager, color data and import/export support.
$removed = @()
Get-ChildItem $root -File -Recurse | Where-Object { $_.Extension -in @('.pdb','.ilk','.exp','.pyc','.pyo') } | ForEach-Object {
  $removed += @{path=$_.FullName.Substring($root.Length+1);bytes=$_.Length}
  Remove-Item -LiteralPath $_.FullName -Force
}
$testdir = Join-Path $root '4.2/python/lib/test'
if (Test-Path $testdir) {
  Get-ChildItem $testdir -File -Recurse | ForEach-Object {$removed += @{path=$_.FullName.Substring($root.Length+1);bytes=$_.Length}}
  Remove-Item $testdir -Recurse -Force
}
$after = (Get-ChildItem $root -File -Recurse | Measure-Object Length -Sum).Sum
New-Item -ItemType Directory -Force evidence,packages,deliver | Out-Null
@{before_bytes=$before;after_bytes=$after;removed=$removed;runtime_commit=$env:GITHUB_SHA} | ConvertTo-Json -Depth 5 | Set-Content evidence/cleanup.json
$iscc = 'C:/Program Files (x86)/Inno Setup 6/ISCC.exe'
if (!(Test-Path $iscc)) {choco install innosetup --yes --no-progress;if ($LASTEXITCODE -ne 0) {throw 'Inno setup failed'}}
$out = (Resolve-Path packages).Path
& $iscc "/DSourceRoot=$root" "/DOutputRoot=$out" installer/blender-small.iss
if ($LASTEXITCODE -ne 0) {throw 'Inno compile failed'}
$seven = 'C:/Program Files/7-Zip/7z.exe'
Push-Location install
& $seven a -t7z -mx=9 -m0=lzma2 -md=256m -ms=on -mmt=2 "$out/blender-windows-portable.7z" '*'
if ($LASTEXITCODE -ne 0) {throw '7z compression failed'}
Pop-Location
Get-ChildItem packages -File | Select-Object Name,Length | ConvertTo-Json | Set-Content evidence/candidate-sizes.json
# Test archive integrity and a fresh extraction, not only the source tree.
& $seven t packages/blender-windows-portable.7z
if ($LASTEXITCODE -ne 0) {throw '7z integrity failed'}
& $seven x packages/blender-windows-portable.7z '-oportable test with spaces' -y
if ($LASTEXITCODE -ne 0) {throw '7z extraction failed'}
foreach ($relative in $requiredLibraries) {
  $extracted = Join-Path 'portable test with spaces' $relative
  if ((Get-FileHash $extracted -Algorithm SHA256).Hash -ne $libraryHashes[$relative]) {throw "Portable library changed: $relative"}
}
$env:PYTHONDONTWRITEBYTECODE = '1'
Invoke-AcceptanceSuite './portable test with spaces/blender.exe' 'portable'
$setup = Get-Item packages/blender-animation-cinematics-4.2.23-setup.exe
$dest = Join-Path $env:RUNNER_TEMP 'Blender compact install with spaces'
$p=Start-Process $setup.FullName -ArgumentList @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',"/DIR=`"$dest`"") -Wait -PassThru
if ($p.ExitCode -ne 0) {throw 'Install failed'}
foreach ($relative in $requiredLibraries) {
  if ((Get-FileHash (Join-Path $dest $relative) -Algorithm SHA256).Hash -ne $libraryHashes[$relative]) {throw "Installed library changed: $relative"}
}
Invoke-AcceptanceSuite (Join-Path $dest 'blender.exe') 'installed'
$installed=(Get-ChildItem $dest -File -Recurse | Measure-Object Length -Sum).Sum
$p=Start-Process "$dest/unins000.exe" -ArgumentList @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART') -Wait -PassThru
if ($p.ExitCode -ne 0 -or (Test-Path "$dest/blender.exe")) {throw 'Uninstall failed'}
$winner=Get-ChildItem packages -File | Sort-Object Length | Select-Object -First 1
Copy-Item $winner.FullName deliver/
@{source_sha=$env:GITHUB_SHA;accepted_scripts=53;accepted_invocations_per_candidate=56;total_accepted_invocations=112;tested_candidates=2;selected=$winner.Name;selected_bytes=$winner.Length;installed_bytes=$installed;tested_on='GitHub Windows runner, not physical Win10';runtime_commit=$env:GITHUB_SHA;removed_only_enumerated_debug_cache_payload=$true;external_rain_fixture_tests='NOT RUN';linux_gui_tests='NOT RUN';full_feature_retention='not exhaustively verified';required_library_sha256=$libraryHashes;installer_and_portable_tests='passed'} | ConvertTo-Json -Depth 4 | Set-Content evidence/result.json
