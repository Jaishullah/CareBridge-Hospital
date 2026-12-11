param([ValidateSet('all', 'backend', 'flutter')][string]$Suite = 'all', [switch]$ExternalDb)
$arguments = @('--test', $Suite)
if ($ExternalDb) { $arguments += '--external-db' }
& "$PSScriptRoot\scripts\invoke-carebridge.ps1" -Arguments $arguments
exit $LASTEXITCODE
