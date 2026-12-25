param([Parameter(Mandatory)][string]$Bundle,[Parameter(Mandatory)][string]$TrustedSha256)
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Bundle).Hash -ne $TrustedSha256) {throw 'Unexpected artifact hash'}
Write-Output 'Matches supplied digest. Confirm the digest came from an authenticated source before opening.'
