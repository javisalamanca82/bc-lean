<#
.SYNOPSIS
  Screenshots of the LOCAL BC container's web client for a Confluence page (/document).

.DESCRIPTION
  Decrypts the user's container credential file (created once by the user with
  Get-Credential | Export-Clixml) into environment variables of the child Python process only,
  runs bc_screenshots.py, then clears them. The password is never printed or written.

.EXAMPLE
  .\bc_screenshots.ps1 -Spec .dev\bcd-123-x\screenshots\shots.json -Out .dev\bcd-123-x\screenshots
  .\bc_screenshots.ps1 -Check -BaseUrl http://saas284cz/BC/ -Out $env:TEMP\bcshot
#>
param(
    [string]$Spec,
    [Parameter(Mandatory = $true)][string]$Out,
    [switch]$Check,
    [string]$BaseUrl,
    [string]$CredentialFile = $env:BC_CONTAINER_CRED
)

$script = Join-Path $PSScriptRoot 'bc_screenshots.py'
$python = (Get-Command python3 -ErrorAction SilentlyContinue)
if (-not $python) { $python = Get-Command python -ErrorAction SilentlyContinue }
if (-not $python) { Write-Error 'Python not found'; exit 2 }

if ($Check) {
    & $python.Source $script --check --base-url $BaseUrl --out $Out
    exit $LASTEXITCODE
}

if (-not $CredentialFile) {
    # Default location shared with /autopilot: one file per container.
    $container = $null
    try {
        $container = ([uri]((Get-Content $Spec -Raw | ConvertFrom-Json).baseUrl)).Host
    } catch { }
    if ($container) { $CredentialFile = Join-Path $env:USERPROFILE ".bcContainerCred\$container.xml" }
}
if (-not $CredentialFile -or -not (Test-Path $CredentialFile)) {
    Write-Error "No credential file. Create it once in your own PowerShell:  Get-Credential -Message 'BC container user' | Export-Clixml `"$env:USERPROFILE\.bcContainerCred\<container>.xml`""
    exit 2
}

$cred = Import-Clixml $CredentialFile
try {
    $env:BC_SHOT_USER = $cred.UserName
    $env:BC_SHOT_PASS = $cred.GetNetworkCredential().Password
    & $python.Source $script --spec $Spec --out $Out
    $code = $LASTEXITCODE
} finally {
    Remove-Item Env:BC_SHOT_PASS -ErrorAction SilentlyContinue
    Remove-Item Env:BC_SHOT_USER -ErrorAction SilentlyContinue
    $cred = $null
}
exit $code
