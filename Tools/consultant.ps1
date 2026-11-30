param([Parameter(ValueFromRemainingArguments=$true)][string[]]$Arguments)
$ErrorActionPreference = 'Stop'
& node (Join-Path $PSScriptRoot 'consultant.mjs') @Arguments
exit $LASTEXITCODE
