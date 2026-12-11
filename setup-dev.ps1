param([switch]$ExternalDb, [switch]$SeedDemo, [switch]$Rebuild)
$arguments = @('--setup')
if ($ExternalDb) { $arguments += '--external-db' }
if ($SeedDemo) { $arguments += '--seed-demo' }
if ($Rebuild) { $arguments += '--rebuild' }
& "$PSScriptRoot\scripts\invoke-carebridge.ps1" -Arguments $arguments
exit $LASTEXITCODE
