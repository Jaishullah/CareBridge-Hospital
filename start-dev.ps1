param([switch]$ExternalDb, [switch]$Rebuild, [switch]$NoBrowser, [int]$Port)
$arguments = @()
if ($ExternalDb) { $arguments += '--external-db' }
if ($Rebuild) { $arguments += '--rebuild' }
if (-not $NoBrowser) { $arguments += '--open' }
if ($PSBoundParameters.ContainsKey('Port')) { $arguments += @('--port', "$Port") }
& "$PSScriptRoot\scripts\invoke-carebridge.ps1" -Arguments $arguments
exit $LASTEXITCODE
