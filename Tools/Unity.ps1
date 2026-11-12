param([ValidateSet('Scene','Test','Build','Open','Capture')][string]$Action = 'Open')
$ErrorActionPreference = 'Stop'
# Some terminal hosts omit this Windows variable; UPM requires it for global config.
if (!$env:ALLUSERSPROFILE) { $env:ALLUSERSPROFILE = [Environment]::GetFolderPath('CommonApplicationData') }
$projectRoot = Split-Path $PSScriptRoot -Parent
$unityEditor = Join-Path $env:LOCALAPPDATA 'UnityEditors\6000.0.73f1\Editor\Unity.exe'
if (!(Test-Path -LiteralPath $unityEditor)) { throw "Unity 6000.0.73f1 not found at $unityEditor" }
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
