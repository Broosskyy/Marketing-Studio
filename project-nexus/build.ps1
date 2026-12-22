# Builds Nexus Ascension on Windows and, on request, plays it with scripted input to test it.
#   .\build.ps1                 Windows build
#   .\build.ps1 -Android        Android APK as well
#   .\build.ps1 -Web            browser build as well
#   .\build.ps1 -Test           start the finished build with the scripted walkthrough (real screenshots, frame times, report)
param([switch]$Android, [switch]$Web, [switch]$Test, [string]$Editor = "")
$ErrorActionPreference = "Stop"
$project = Join-Path $PSScriptRoot "Unity"
$version = ((Get-Content (Join-Path $project "ProjectSettings\ProjectVersion.txt"))[0] -split ": ")[1].Trim()
if (-not $Editor) {
    $places = @("$env:ProgramFiles\Unity\Hub\Editor\$version\Editor\Unity.exe")
    $custom = Join-Path $env:APPDATA "UnityHub\secondaryInstallPath.json"
    if (Test-Path $custom) { $dir = (Get-Content $custom -Raw).Trim().Trim('"') -replace '\\\\', '\'; if ($dir) { $places += "$dir\$version\Editor\Unity.exe" } }
    $Editor = $places | Where-Object { Test-Path $_ } | Select-Object -First 1
}
if (-not $Editor) { throw "Unity $version was not found. Install it in Unity Hub or pass -Editor <path to Unity.exe>." }
$logs = Join-Path $project "Logs"; New-Item -ItemType Directory -Force $logs | Out-Null

function Invoke-Build([string]$method, [string]$target, [string]$result) {
    $log = Join-Path $logs "$method.log"; Write-Host "$method started, log: $log"
    $p = Start-Process $Editor -Wait -PassThru -ArgumentList @("-batchmode", "-quit", "-projectPath", "`"$project`"", "-buildTarget", $target, "-executeMethod", "Nexus.EditorTools.NexusSetup.$method", "-logFile", "`"$log`"")
    if ($p.ExitCode -ne 0 -or -not (Test-Path (Join-Path $project $result))) { Select-String -Path $log -Pattern "error CS|Nexus:|Error building|license" | Select-Object -Last 20 | ForEach-Object { Write-Host $_.Line }; throw "$method failed with exit code $($p.ExitCode)" }
    Write-Host "$method finished: $(Join-Path $project $result)"
}

Invoke-Build "BuildWindows" "Win64" "Builds\Windows\NexusAscension.exe"
if ($Android) { Invoke-Build "BuildAndroid" "Android" "Builds\Android\NexusAscension.apk" }
if ($Web) { Invoke-Build "BuildWeb" "WebGL" "Builds\Web\index.html" }
if ($Test) {
    foreach ($part in "opening", "city", "districts", "play", "arms", "moves", "powers", "troops", "postmaster", "menus", "show", "person", "modes", "look", "chapter2", "chapter3", "chapter4", "chapter5", "chapter6", "sidequests", "replay") {
        $out = Join-Path $project "Shots\$part"; New-Item -ItemType Directory -Force $out | Out-Null
        Start-Process (Join-Path $project "Builds\Windows\NexusAscension.exe") -Wait -ArgumentList @("-nexus-walk", "-nexus-part", $part, "-nexus-out", "`"$out`"", "-screen-width", "1920", "-screen-height", "1080", "-screen-fullscreen", "0", "-logFile", "`"$out\player.log`"")
        Write-Host "== $part"; $report = Join-Path $out "report.txt"; if (Test-Path $report) { Get-Content $report -TotalCount 5; Select-String -Path $report -Pattern "^FAIL|ERROR" | ForEach-Object { $_.Line } } else { Write-Host "no report, see $out\player.log" }
    }
}
