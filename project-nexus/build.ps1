# Builds Nexus Ascension on Windows and, on request, plays it with scripted input to test it.
#   .\build.ps1                 Windows build
#   .\build.ps1 -Android        Android APK as well, with its report: Unity\Builds\Android\NexusAscension.apk and .txt
#   .\build.ps1 -Android -SkipBuild    only the APK
#   .\build.ps1 -Web            browser build as well
#   .\build.ps1 -Test           start the finished build with the scripted walkthrough (real screenshots, frame times, report)
#   .\build.ps1 -Test -SkipBuild -Parts city,look    repeat single parts with the build that is already there
#   .\build.ps1 -Test -Jobs 3   several parts at once. Quicker for the checks, but the frame times then mean nothing
param([switch]$Android, [switch]$Web, [switch]$Test, [switch]$SkipBuild, [string[]]$Parts, [int]$Jobs = 1, [string]$Editor = "")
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

function Invoke-Build([string]$method, [string]$target, [string]$result, [string]$class = "NexusSetup") {
    $log = Join-Path $logs "$method.log"; Write-Host "$method started, log: $log"
    $p = Start-Process $Editor -Wait -PassThru -ArgumentList @("-batchmode", "-quit", "-projectPath", "`"$project`"", "-buildTarget", $target, "-executeMethod", "Nexus.EditorTools.$class.$method", "-logFile", "`"$log`"")
    if ($p.ExitCode -ne 0 -or -not (Test-Path (Join-Path $project $result))) { Select-String -Path $log -Pattern "error CS|Nexus:|Error building|license|FAILURE:|What went wrong|Could not resolve|error:" | Select-Object -Last 20 | ForEach-Object { Write-Host $_.Line }; throw "$method failed with exit code $($p.ExitCode)" }
    Write-Host "$method finished: $(Join-Path $project $result)"
}

if (-not $SkipBuild) { Invoke-Build "BuildWindows" "Win64" "Builds\Windows\NexusAscension.exe" }
if ($Android) {
    . (Join-Path $PSScriptRoot "Tools\android\tools.ps1")
    $tools = Find-AndroidTools $PSScriptRoot $Editor
    if (-not $tools.Module) { throw "The Unity module `"Android Build Support`" is missing in $(Split-Path $Editor). It has to be added once, with administrator rights. How: Docs\OverhaulV2\ANDROID_BUILD_AND_MOBILE.md. No APK was built." }
    foreach ($n in "Sdk", "Ndk", "Jdk") { if (-not $tools.$n) { throw "The Android $n was not found. Install it with the Unity module (Android SDK and NDK tools, OpenJDK)." }; Write-Host "$n  $($tools.$n)" }
    $env:NEXUS_ANDROID_SDK = $tools.Sdk; $env:NEXUS_ANDROID_NDK = $tools.Ndk; $env:NEXUS_ANDROID_JDK = $tools.Jdk
    & (Join-Path $PSScriptRoot "Tools\android\key.ps1")
    $keys = Join-Path $PSScriptRoot "private\android"
    try {
        # Only this process and the Unity it starts know the password, and only while they run.
        $env:NEXUS_KEYSTORE = Join-Path $keys "nexus-test.keystore"
        $env:NEXUS_KEYSTORE_PASS = (New-Object System.Management.Automation.PSCredential "key", ((Get-Content (Join-Path $keys "nexus-test.pass") -Raw).Trim() | ConvertTo-SecureString)).GetNetworkCredential().Password
        Invoke-Build "BuildAndroid" "Android" "Builds\Android\NexusAscension.apk" "AndroidBuild"
    }
    finally { $env:NEXUS_KEYSTORE_PASS = $null }
    & (Join-Path $PSScriptRoot "Tools\android\report.ps1"); if ($LASTEXITCODE) { throw "The APK was built, but its check found problems. See above." }
}
if ($Web) { Invoke-Build "BuildWeb" "WebGL" "Builds\Web\index.html" }
if ($Test) {
    $all = "opening", "city", "districts", "play", "arms", "moves", "powers", "troops", "postmaster", "menus", "show", "person", "modes", "look", "chapter2", "chapter3", "chapter4", "chapter5", "chapter6", "sidequests", "replay"
    if ($Parts) { $all = $Parts | ForEach-Object { $_ -split "," } | Where-Object { $_ } }
    $exe = Join-Path $project "Builds\Windows\NexusAscension.exe"; if (-not (Test-Path $exe)) { throw "No build at $exe. Run without -SkipBuild first." }
    $waiting = [System.Collections.Queue]::new(@($all)); $running = @(); $bad = 0
    while ($waiting.Count -or $running.Count) {
        while ($waiting.Count -and $running.Count -lt [Math]::Max(1, $Jobs)) {
            $part = $waiting.Dequeue(); $out = Join-Path $project "Shots\$part"; New-Item -ItemType Directory -Force $out | Out-Null
            Get-ChildItem $out -File | Where-Object { $_.Name -match '^\d\d+_.*\.png$|^report\.txt$|^player\.log$' } | Remove-Item
            $extra = if ($Jobs -gt 1) { "-nexus-cap", "60" } else { @() }   # side by side the games share the processor
            $p = Start-Process $exe -PassThru -ArgumentList ($extra+@("-nexus-walk", "-nexus-part", $part, "-nexus-out", "`"$out`"", "-screen-width", "1920", "-screen-height", "1080", "-screen-fullscreen", "0", "-logFile", "`"$out\player.log`""))
            $null = $p.Handle; $running += [pscustomobject]@{ Part = $part; Out = $out; Process = $p; Since = Get-Date }
        }
        Start-Sleep -Milliseconds 500
        foreach ($r in @($running | Where-Object { $_.Process.HasExited })) {
            $report = Join-Path $r.Out "report.txt"; Write-Host ("== {0}   ({1:N0} s, exit code {2})" -f $r.Part, ((Get-Date)-$r.Since).TotalSeconds, $r.Process.ExitCode)
            if (Test-Path $report) { Get-Content $report -TotalCount 6 -Encoding UTF8 | Select-Object -Skip 1; Select-String -Path $report -Pattern "^FAIL|ERROR" -CaseSensitive -Encoding UTF8 | ForEach-Object { $_.Line } } else { Write-Host "no report, see $($r.Out)\player.log" }
            if ($r.Process.ExitCode -ne 0 -or -not (Test-Path $report)) { $bad++ }
        }
        $running = @($running | Where-Object { -not $_.Process.HasExited })
    }
    Write-Host "$($all.Count) parts played, $bad with problems"
}
