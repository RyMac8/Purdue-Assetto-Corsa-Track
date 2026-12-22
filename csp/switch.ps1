# Switches between the three Custom Shaders Patch presets of the West Lafayette track, or back to how the game was before.
#   powershell -ExecutionPolicy Bypass -File csp\switch.ps1 Balanced      (Performance, Balanced, Best, Back, Status)
# It only touches: the six preset files in Documents\Assetto Corsa\cfg\extension, and the name of dwrite.dll in the game folder (that name turns CSP on or off).
# The first switch keeps a copy of those six files and of the on/off state; "Back" puts exactly that back.
param([Parameter(Mandatory=$true)][ValidateSet('Performance','Balanced','Best','Back','Status')][string]$Preset,
 [string]$Game='C:\Program Files (x86)\Steam\steamapps\common\assettocorsa',
 [string]$Settings=(Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Assetto Corsa\cfg'))
$ErrorActionPreference='Stop'
$files='extra_fx.ini','grass_fx.ini','lighting_fx.ini','reflections_fx.ini','smart_shadows.ini','weather_fx.ini'
$ext=Join-Path $Settings 'extension'; $keep=Join-Path $Settings 'extension_before_presets'; $on=Join-Path $Game 'dwrite.dll'; $off=Join-Path $Game 'dwrite.dll.off'
function Test-Csp { if (Test-Path -LiteralPath $on) { 'on' } elseif (Test-Path -LiteralPath $off) { 'off' } else { 'missing' } }
function Set-Csp([string]$want) {
 $now=Test-Csp
 if ($now -eq 'missing') { throw 'Neither dwrite.dll nor dwrite.dll.off is in the game folder: CSP is not installed there.' }
 if ($want -eq 'on' -and $now -eq 'off') { Rename-Item -LiteralPath $off 'dwrite.dll' }
 if ($want -eq 'off' -and $now -eq 'on') { if (Test-Path -LiteralPath $off) { throw 'Both dwrite.dll and dwrite.dll.off exist; nothing changed.' }; Rename-Item -LiteralPath $on 'dwrite.dll.off' }
}
if ($Preset -eq 'Status') {
 $f=Join-Path $keep 'now.txt'; $n='none of the three (your own settings)'; if (Test-Path -LiteralPath $f) { $n=Get-Content -LiteralPath $f -TotalCount 1 }
 "CSP is $(Test-Csp). Preset: $n"; return
}
if (Get-Process -Name acs -ErrorAction SilentlyContinue) { throw 'The game is running. Close it first; nothing was changed.' }
if ((Test-Csp) -eq 'missing') { throw 'CSP was not found in the game folder; nothing was changed.' }
if ($Preset -eq 'Back') {
 if (-not (Test-Path -LiteralPath (Join-Path $keep 'csp.txt'))) { 'Nothing to put back: no preset has been switched on yet.'; return }
 foreach ($f in $files) { $b=Join-Path $keep $f; $t=Join-Path $ext $f; if (Test-Path -LiteralPath $b) { Copy-Item -LiteralPath $b $t -Force } elseif (Test-Path -LiteralPath $t) { Remove-Item -LiteralPath $t } }
 $was=(Get-Content -LiteralPath (Join-Path $keep 'csp.txt') -TotalCount 1).Trim(); Set-Csp $was
 Remove-Item -LiteralPath $keep -Recurse; "Your own settings are back. CSP is $(Test-Csp), as before."; return
}
$dir=if ($Preset -eq 'Best') { 'Best looking' } else { $Preset }; $src=Join-Path (Join-Path $PSScriptRoot 'presets') $dir
foreach ($f in $files) { if (-not (Test-Path -LiteralPath (Join-Path $src $f))) { throw "Preset file missing: $f; nothing was changed." } }
if (-not (Test-Path -LiteralPath $ext)) { New-Item -ItemType Directory $ext | Out-Null }
if (-not (Test-Path -LiteralPath (Join-Path $keep 'csp.txt'))) {
 New-Item -ItemType Directory -Force $keep | Out-Null
 foreach ($f in $files) { $t=Join-Path $ext $f; if (Test-Path -LiteralPath $t) { Copy-Item -LiteralPath $t (Join-Path $keep $f) } }
 Set-Content -LiteralPath (Join-Path $keep 'csp.txt') (Test-Csp) -Encoding ascii
}
foreach ($f in $files) { Copy-Item -LiteralPath (Join-Path $src $f) (Join-Path $ext $f) -Force }
Set-Csp 'on'; Set-Content -LiteralPath (Join-Path $keep 'now.txt') $dir -Encoding ascii
"$dir is on. To go back to before: csp\switch.ps1 Back"
