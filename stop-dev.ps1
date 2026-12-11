param([switch]$Database)
$arguments = @('--stop')
if ($Database) { $arguments += '--stop-db' }
& "$PSScriptRoot\scripts\invoke-carebridge.ps1" -Arguments $arguments
exit $LASTEXITCODE
