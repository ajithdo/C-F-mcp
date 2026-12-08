[CmdletBinding()]
param(
    [string]$ProfileName = $env:SUPRA_CLI_PROFILE,
    [string]$ProfileDir,
    [string]$ProfileDirectory = "Default",
    [int]$Port = 9334,
    [string]$Url = "https://labs.google/fx/tools/flow?hl=en",
    [switch]$NoNavigate
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Find-Chrome {
    $candidates = @(
        (Join-Path $env:ProgramFiles "Google\Chrome\Application\chrome.exe"),
        (Join-Path ${env:ProgramFiles(x86)} "Google\Chrome\Application\chrome.exe"),
        (Join-Path $env:LOCALAPPDATA "Google\Chrome\Application\chrome.exe")
    )

    foreach ($candidate in $candidates) {
        if ($candidate -and (Test-Path -LiteralPath $candidate)) {
            return $candidate
        }
    }

    $cmd = Get-Command chrome.exe -ErrorAction SilentlyContinue
    if ($cmd) {
        return $cmd.Source
    }

    throw "Google Chrome was not found. Pass a Chrome path manually by editing this script, or install Chrome."
}

function Get-CandidateSupraHomes {
    $candidateHomes = @()

    if ($env:SUPRA_CLI_HOME) {
        $candidateHomes += $env:SUPRA_CLI_HOME
    }

    if ($env:LOCALAPPDATA) {
        $candidateHomes += (Join-Path $env:LOCALAPPDATA "supra")
        $candidateHomes += (Join-Path $env:LOCALAPPDATA "Supra\supra")
    }

    if ($HOME) {
        $candidateHomes += (Join-Path $HOME ".local\share\supra")
    }

    return $candidateHomes | Where-Object { $_ } | Select-Object -Unique
}

function Resolve-SupraProfileDir {
    param(
        [string]$Name,
        [string]$ExplicitDir
    )

    if ($ExplicitDir) {
        $resolved = Resolve-Path -LiteralPath $ExplicitDir -ErrorAction Stop
        return $resolved.Path
    }

    if (-not $Name) {
        $Name = "default"
    }

    foreach ($candidateHome in Get-CandidateSupraHomes) {
        $candidate = Join-Path $candidateHome "profile_$Name"
        if (Test-Path -LiteralPath $candidate) {
            $resolved = Resolve-Path -LiteralPath $candidate -ErrorAction Stop
            return $resolved.Path
        }
    }

    $searched = (Get-CandidateSupraHomes | ForEach-Object { Join-Path $_ "profile_$Name" }) -join "`n  "
    throw "Could not find supra profile '$Name'. Searched:`n  $searched`nPass -ProfileDir explicitly."
}

$chrome = Find-Chrome
$resolvedProfileDir = Resolve-SupraProfileDir -Name $ProfileName -ExplicitDir $ProfileDir

$argsList = @(
    "--remote-debugging-port=$Port",
    "--user-data-dir=$resolvedProfileDir",
    "--profile-directory=$ProfileDirectory",
    "--no-first-run",
    "--no-default-browser-check"
)

if (-not $NoNavigate) {
    $argsList += $Url
}

Write-Host "Launching Chrome:"
Write-Host "  chrome:  $chrome"
Write-Host "  profile: $resolvedProfileDir"
Write-Host "  dir:     $ProfileDirectory"
Write-Host "  CDP:     http://127.0.0.1:$Port"
Write-Host ""
Write-Host "Keep this Chrome window open while running scripts\run-cdp-smoke.ps1."

Start-Process -FilePath $chrome -ArgumentList $argsList | Out-Null
