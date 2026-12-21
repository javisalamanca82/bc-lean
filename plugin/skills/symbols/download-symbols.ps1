<#
.SYNOPSIS
    Fill an AL app's .alpackages folder from its app.json - no BC container needed.

.DESCRIPTION
    - Microsoft packages (Application + its platform chain, and every Microsoft dependency such as
      the localization apps) are downloaded from Microsoft's public symbols NuGet feed with
      BcContainerHelper's Download-BcNuGetPackageToFolder.
    - Non-Microsoft dependencies (ISV apps, the repo's own apps, AppSource apps) are not on any public
      feed. They are copied from .alpackages folders already present elsewhere in the repo, taking
      the highest version that satisfies app.json. Anything still missing is reported.

.PARAMETER AppPath
    Folder containing app.json. Default: current directory.

.PARAMETER Country
    Localization code. Default: "country" in .AL-Go/settings.json, else $env:BC_COUNTRY, else w1.

.PARAMETER Target
    Output folder. Default: <AppPath>\.alpackages.
#>
[CmdletBinding()]
param(
    [string]$AppPath = (Get-Location).Path,
    [string]$Country,
    [string]$Target
)

$ErrorActionPreference = 'Stop'
$feed = 'https://dynamicssmb2.pkgs.visualstudio.com/DynamicsBCPublicFeeds/_packaging/MSSymbols/nuget/v3/index.json'

$AppPath = (Resolve-Path $AppPath).Path
$appJsonPath = Join-Path $AppPath 'app.json'
if (-not (Test-Path $appJsonPath)) { throw "No app.json in $AppPath" }
$app = [IO.File]::ReadAllText($appJsonPath, [Text.Encoding]::UTF8) | ConvertFrom-Json
if (-not $Target) { $Target = Join-Path $AppPath '.alpackages' }
New-Item -ItemType Directory -Force $Target | Out-Null

$repoRoot = $AppPath
while ($repoRoot -and -not (Test-Path (Join-Path $repoRoot '.git'))) { $repoRoot = Split-Path $repoRoot -Parent }

if (-not $Country) {
    $Country = if ($env:BC_COUNTRY) { $env:BC_COUNTRY } else { 'w1' }
    if ($repoRoot) {
        $alGo = Join-Path $repoRoot '.AL-Go\settings.json'
        if (Test-Path $alGo) {
            $c = ([IO.File]::ReadAllText($alGo) | ConvertFrom-Json).country
            if ($c) { $Country = $c }
        }
    }
}

function Get-VersionRange([string]$version) {
    $v = [version]$version
    "[$($v.Major).$($v.Minor).0.0,$($v.Major).$($v.Minor + 1).0.0)"
}

function Read-AppManifest([string]$file) {
    # .app = 40-byte NAVX header + zip containing NavxManifest.xml
    Add-Type -AssemblyName System.IO.Compression -ErrorAction SilentlyContinue
    $bytes = [IO.File]::ReadAllBytes($file)
    $start = -1
    for ($i = 0; $i -lt [Math]::Min($bytes.Length - 4, 4096); $i++) {
        if ($bytes[$i] -eq 0x50 -and $bytes[$i + 1] -eq 0x4B -and $bytes[$i + 2] -eq 3 -and $bytes[$i + 3] -eq 4) { $start = $i; break }
    }
    if ($start -lt 0) { return $null }   # runtime/protected package - no readable manifest
    $ms = New-Object IO.MemoryStream(, $bytes[$start..($bytes.Length - 1)])
    try {
        $zip = New-Object IO.Compression.ZipArchive($ms)
        $entry = $zip.GetEntry('NavxManifest.xml')
        if (-not $entry) { return $null }
        $reader = New-Object IO.StreamReader($entry.Open())
        $xml = [xml]$reader.ReadToEnd()
        $reader.Close()
        $a = $xml.Package.App
        [pscustomobject]@{ Id = $a.Id.ToLower(); Name = $a.Name; Version = [version]$a.Version; File = $file }
    } catch { $null } finally { $ms.Dispose() }
}

Import-Module BcContainerHelper -WarningAction SilentlyContinue 3>$null 6>$null | Out-Null
$results = New-Object System.Collections.Generic.List[object]

function Save-Microsoft([string]$package, [string]$label, [string]$version, [string]$deps) {
    try {
        Download-BcNuGetPackageToFolder -nuGetServerUrl $feed -packageName $package `
            -version (Get-VersionRange $version) -select Latest -folder $Target `
            -installedCountry $Country -downloadDependencies $deps -ErrorAction Stop *>&1 | Out-Null
        $results.Add([pscustomobject]@{ Dependency = $label; Source = 'Microsoft NuGet'; Status = 'OK' })
    } catch {
        $results.Add([pscustomobject]@{ Dependency = $label; Source = 'Microsoft NuGet'; Status = "FAILED: $($_.Exception.Message)" })
    }
}

# 1. Application + platform chain (Base Application, System Application, Business Foundation, System)
Save-Microsoft "Microsoft.Application.$($Country.ToUpper()).symbols" 'Application (+ platform)' $app.application 'all'

# 2. Every declared dependency
$repoPackages = $null
foreach ($dep in @($app.dependencies)) {
    if (-not $dep) { continue }
    $id = ($dep.id, $dep.appId | Where-Object { $_ } | Select-Object -First 1).ToLower()
    $label = "$($dep.name) $($dep.version)"
    if ($dep.publisher -eq 'Microsoft') {
        # Microsoft apps ship with the platform: take the build matching "application", not the
        # (often older) minimum declared on the dependency.
        Save-Microsoft $id $label $app.application 'none'
        continue
    }
    if ($null -eq $repoPackages) {
        $repoPackages = @()
        if ($repoRoot) {
            $repoPackages = Get-ChildItem $repoRoot -Recurse -Filter *.app -File -ErrorAction SilentlyContinue |
                Where-Object { $_.FullName -match '\\\.alpackages\\' -and $_.DirectoryName -ne $Target } |
                ForEach-Object { Read-AppManifest $_.FullName } | Where-Object { $_ }
        }
    }
    $best = $repoPackages | Where-Object { $_.Id -eq $id -and $_.Version -ge [version]$dep.version } |
        Sort-Object Version -Descending | Select-Object -First 1
    if ($best) {
        # \\?\ prefix: some ISV package file names are long enough to break MAX_PATH in deep folders
        $destFile = Join-Path $Target (Split-Path $best.File -Leaf)
        [IO.File]::Copy("\\?\$([IO.Path]::GetFullPath($best.File))", "\\?\$([IO.Path]::GetFullPath($destFile))", $true)
        $results.Add([pscustomobject]@{ Dependency = $label; Source = "repo: $($best.Version) from $(Split-Path (Split-Path $best.File -Parent) -Parent | Split-Path -Leaf)"; Status = 'OK' })
    } else {
        $results.Add([pscustomobject]@{ Dependency = $label; Source = '-'; Status = 'MISSING - download from a container (AL: Download Symbols) or compile that app' })
    }
}

"App: $($app.name)  |  Country: $Country  |  Target: $Target"
$results | Format-Table -AutoSize -Wrap | Out-String -Width 220
if ($results | Where-Object { $_.Status -ne 'OK' }) { exit 1 }
exit 0
