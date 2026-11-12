param([Parameter(ValueFromRemainingArguments=$true)][string[]]$Arguments)
$ErrorActionPreference = 'Stop'
$client = Join-Path $env:USERPROFILE 'Documents\AI workplace\tools\omniroute-development\omni-dev.ps1'
if (-not (Test-Path -LiteralPath $client)) { throw 'Shared OmniRoute client not found' }
if (($Arguments -contains 'ask' -or $Arguments -contains 'pair') -and -not ($Arguments -contains '--dry-run')) { throw 'Live requests require verified free route; use shared client only after recording route evidence. Project entry point permits models/report/dry-run.' }
& $client @Arguments
exit $LASTEXITCODE
