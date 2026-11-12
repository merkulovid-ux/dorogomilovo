param([ValidateSet('Unity','Blender','Server')][string]$Action='Unity')
$ErrorActionPreference='Stop'
$projectRoot=Split-Path $PSScriptRoot -Parent
$env:UNITY_MCP_DISABLE_TELEMETRY='true'
$env:ALLUSERSPROFILE=[Environment]::GetFolderPath('CommonApplicationData')
$env:DCC_MCP_GATEWAY_REMOTE_PORT='0'
switch($Action){
 'Server' {
  if(!(Test-NetConnection -ComputerName 127.0.0.1 -Port 8080 -InformationLevel Quiet -WarningAction SilentlyContinue)){
   Start-Process -FilePath "$PSScriptRoot\.venv-unity-mcp\Scripts\mcp-for-unity.exe" -ArgumentList '--transport http --http-host 127.0.0.1 --http-port 8080 --project-scoped-tools' -WorkingDirectory $projectRoot -WindowStyle Hidden -RedirectStandardOutput "$projectRoot\Evidence\ToolSetup\unity-server.stdout.log" -RedirectStandardError "$projectRoot\Evidence\ToolSetup\unity-server.stderr.log"
  }
 }
 'Unity' {
  & $PSCommandPath -Action Server
  Start-Process -FilePath "$env:LOCALAPPDATA\UnityEditors\6000.0.73f1\Editor\Unity.exe" -ArgumentList @('-projectPath',('"'+$projectRoot+'"'),'-executeMethod','WorkflowSetup.OpenProjectForMcp') -WindowStyle Hidden
 }
 'Blender' {
  Start-Process -FilePath 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -WorkingDirectory $projectRoot -WindowStyle Hidden
 }
}
