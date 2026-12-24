# Installs the finished APK on a phone that is connected by USB, and can play the test bot on it. For people who are used to it;
# without a computer it works by opening the APK file on the phone, see Docs/OverhaulV2/ANDROID_BUILD_AND_MOBILE.md.
#   .\Tools\android\install.ps1                  look at the phone, install, start
#   .\Tools\android\install.ps1 -Test touch      afterwards play one part of the test bot and copy report and pictures to Unity\Shots\phone_<model>\<part>
#   .\Tools\android\install.ps1 -Test touch -SkipInstall -Options "-nexus-level 1"
# The phone must be unlocked, "USB debugging" switched on, and the question on its screen answered by its owner.
param([string]$Apk = "", [string]$Test = "", [string]$Options = "", [switch]$SkipInstall, [string]$Device = "", [int]$Minutes = 15)
$ErrorActionPreference = "Stop"
. "$PSScriptRoot\tools.ps1"
$project = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path; $id = "works.meridian.nexusascension"; $activity = "$id/com.unity3d.player.UnityPlayerActivity"
if (-not $Apk) { $Apk = Join-Path $project "Unity\Builds\Android\NexusAscension.apk" }
if (-not $SkipInstall -and -not (Test-Path $Apk)) { throw "There is no APK at $Apk. Build it first: .\build.ps1 -Android" }
$t = Find-AndroidTools $project; if (-not $t.Adb) { throw "adb.exe was not found. It comes with the Android SDK." }

$found = @((Read-Program $t.Adb @("devices")).Text -split "`r?`n" | Where-Object { $_ -match "^(\S+)\s+(device|unauthorized|offline)\s*$" } | ForEach-Object { [pscustomobject]@{ Id = $Matches[1]; State = $Matches[2] } })
if ($Device) { $found = @($found | Where-Object Id -eq $Device) }
if (-not $found) { throw "No phone found. Connect it by USB, unlock it and switch on USB debugging in its developer options." }
if ($found.Count -gt 1) { throw "Several devices are connected. Choose one with -Device: $($found.Id -join ', ')" }
if ($found[0].State -ne "device") { throw "The phone answers `"$($found[0].State)`". Unlock it and confirm the question about USB debugging on its screen." }
$serial = $found[0].Id
function Adb([string[]]$a) { Read-Program $t.Adb (@("-s", $serial)+$a) }
function Prop([string]$n) { (Adb @("shell", "getprop", $n)).Text.Trim() }

$model = "$(Prop 'ro.product.manufacturer') $(Prop 'ro.product.model')"; $api = [int](Prop "ro.build.version.sdk"); $abis = Prop "ro.product.cpu.abilist"
$memory = [int64]([regex]::Match((Adb @("shell", "cat", "/proc/meminfo")).Text, "MemTotal:\s+(\d+)").Groups[1].Value)/1024; $free = [int64]((((Adb @("shell", "df", "-k", "/data")).Text -split "`n")[1] -split "\s+")[3])/1024
Write-Host ("{0}, Android {1} (API {2}), {3}, {4:N0} MB memory, {5:N0} MB free" -f $model, (Prop "ro.build.version.release"), $api, $abis, $memory, $free)
if ($api -lt 26) { throw "This phone is too old: Android 8.0 or newer is needed." }
if ($abis -notmatch "arm64-v8a") { throw "This phone has no 64 bit ARM processor, the game cannot run on it." }
if (-not $SkipInstall) {
    $need = (Get-Item $Apk).Length/1MB*2.2; if ($free -lt $need) { throw ("Not enough free memory on the phone: {0:N0} MB are needed." -f $need) }
    Write-Host "Installing, this takes a few minutes ..."; $r = Adb @("install", "-r", $Apk)
    if ($r.Text -notmatch "Success") { $all = $r.Text+$r.Error; if ($all -match "UPDATE_INCOMPATIBLE") { throw "A version with another signature is installed. It has to be uninstalled on the phone first, that also deletes its save game." }; throw "Installation failed: $($all.Trim())" }
    Write-Host "Installed."
}
if (-not $Test) { $null = Adb @("shell", "am", "start", "-n", $activity); Write-Host "Started."; return }

$there = "/sdcard/Android/data/$id/files/walkthrough_$Test"; $here = Join-Path $project ("Unity\Shots\phone_{0}\{1}" -f ($model -replace '[^A-Za-z0-9]+', '_'), $Test); New-Item -ItemType Directory -Force $here | Out-Null
$null = Adb @("shell", "am", "force-stop", $id); $null = Adb @("shell", "rm", "-rf", $there); $null = Adb @("logcat", "-c")
$null = Adb @("shell", "am start -n $activity -e unity '-nexus-walk -nexus-part $Test -nexus-out $there $Options'")
Write-Host "Playing `"$Test`" on the phone. Please do not touch it ..."
$end = (Get-Date).AddMinutes($Minutes); $done = $false
while ((Get-Date) -lt $end) { Start-Sleep 5; if ((Adb @("shell", "ls", "$there/report.txt")).Code -eq 0) { $done = $true; break }; if (-not (Adb @("shell", "pidof", $id)).Text.Trim()) { break } }
$null = Adb @("pull", "$there/.", $here); [IO.File]::WriteAllText((Join-Path $here "logcat.txt"), (Adb @("logcat", "-d", "-s", "Unity", "AndroidRuntime", "DEBUG", "ActivityManager", "lowmemorykiller")).Text)
if (-not $done) { throw "The test did not finish. The phone's log is in $here\logcat.txt" }
Get-Content (Join-Path $here "report.txt") -TotalCount 7 -Encoding UTF8; Get-Content (Join-Path $here "report.txt") -Encoding UTF8 | Where-Object { $_ -match "^FAIL|ERROR" }; Write-Host "Report and pictures: $here"
