param([ValidateSet('android-arm64', 'android-x64')][string]$Target = 'android-arm64', [string]$ApiBaseUrl)
$arguments = @('--build-android', '--android-target', $Target)
if ($ApiBaseUrl) { $arguments += @('--api-base-url', $ApiBaseUrl) }
& "$PSScriptRoot\scripts\invoke-carebridge.ps1" -Arguments $arguments
exit $LASTEXITCODE
