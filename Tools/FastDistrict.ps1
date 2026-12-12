param([switch]$Compare)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path $PSScriptRoot -Parent)
try {
    if (Get-Process blender -ErrorAction SilentlyContinue) { throw 'Blender active' }
    $blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
    & $blender --background --factory-startup --python-exit-code 1 --python Tools/district_fast.py -- --reuse
    if ($LASTEXITCODE) { throw 'Preview failed' }
    if ($Compare) {
        & $blender --background --factory-startup --python-exit-code 1 Evidence/Sprint28/Gallery28.blend --python Tools/district_compare.py
        if ($LASTEXITCODE) { throw 'Comparison failed' }
    }
} finally { Pop-Location }
