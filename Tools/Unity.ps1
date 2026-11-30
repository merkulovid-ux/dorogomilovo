param([ValidateSet('Scene','Test','Build','Open','Capture')][string]$Action = 'Open')
$ErrorActionPreference = 'Stop'
# Some terminal hosts omit this Windows variable; UPM requires it for global config.
if (!$env:ALLUSERSPROFILE) { $env:ALLUSERSPROFILE = [Environment]::GetFolderPath('CommonApplicationData') }
$projectRoot = Split-Path $PSScriptRoot -Parent
$unityCandidates = @(
 (Join-Path $env:LOCALAPPDATA 'UnityEditors\6000.0.73f1\Editor\Unity.exe'),
 (Join-Path $env:LOCALAPPDATA 'Packages\OpenAI.Codex_2p2nqsd0c76g0\LocalCache\Local\UnityEditors\6000.0.73f1\Editor\Unity.exe')
)
$unityEditor = $unityCandidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (!$unityEditor) { throw "Unity 6000.0.73f1 not found in: $($unityCandidates -join ', ')" }
$evidenceDir = Join-Path $projectRoot 'Evidence'
New-Item -ItemType Directory -Force -Path $evidenceDir | Out-Null
$unityArgs = @('-projectPath', ('"' + $projectRoot + '"'))
switch ($Action) {
 'Open' { & (Join-Path $PSScriptRoot 'Workflow.ps1') -Action Unity; return }
 'Scene' { $unityArgs += @('-batchmode','-quit','-executeMethod','Dorogomilovo.Editor.ProjectTools.CreateProjectScene') }
 'Build' { $unityArgs += @('-batchmode','-quit','-buildTarget','Win64','-executeMethod','Dorogomilovo.Editor.ProjectTools.BuildWindows') }
 'Capture' { $unityArgs += @('-batchmode','-quit','-executeMethod','Dorogomilovo.Editor.ProjectTools.CaptureReference') }
 'Test' { $unityArgs += @('-batchmode','-executeMethod','WorkflowSetup.PrepareTests','-runTests','-testPlatform','EditMode','-testResults',('"' + (Join-Path $evidenceDir 'editmode-results.xml') + '"')) }
}
$unityArgs += @('-logFile', ('"' + (Join-Path $evidenceDir ($Action.ToLower() + '.log')) + '"'))
$taskUnityProcess = Start-Process -FilePath $unityEditor -ArgumentList $unityArgs -WindowStyle Hidden -PassThru -Wait
exit $taskUnityProcess.ExitCode
