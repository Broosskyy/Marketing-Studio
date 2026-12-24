# Looks into a finished APK and writes down what it is: size, SHA-256, version, Android version, processor type, permissions, signature.
#   .\Tools\android\report.ps1 [-Apk <file>] [-Out <text file>]
# Exit code 1 when something is wrong that would keep it from being installed or that nobody asked for.
# This checks the file. Whether the game runs well on a phone can only be seen on a phone.
param([string]$Apk = "", [string]$Out = "")
$ErrorActionPreference = "Stop"
. "$PSScriptRoot\tools.ps1"
$project = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
if (-not $Apk) { $Apk = Join-Path $project "Unity\Builds\Android\NexusAscension.apk" }
if (-not (Test-Path $Apk)) { Write-Host "There is no APK at $Apk"; exit 1 }
$Apk = (Resolve-Path $Apk).Path; if (-not $Out) { $Out = [IO.Path]::ChangeExtension($Apk, ".txt") }
$t = Find-AndroidTools $project; $lines = New-Object System.Collections.Generic.List[string]; $script:bad = 0
function Say([string]$name, $value) { $lines.Add(("{0,-22}{1}" -f $name, $value)) }
function Check([string]$what, [bool]$ok, [string]$note = "") { if (-not $ok) { $script:bad++ }; $lines.Add($(if ($ok) { "PASS  " } else { "FAIL  " })+$what+$(if ($note) { ": $note" } else { "" })) }

$file = Get-Item $Apk
Say "File" $Apk
Say "Size" ("{0:N1} MB ({1} bytes)" -f ($file.Length/1MB), $file.Length)
Say "SHA-256" (Get-FileHash $Apk -Algorithm SHA256).Hash.ToLowerInvariant()
Say "Built" $file.LastWriteTime.ToString("yyyy-MM-dd HH:mm")

# ---- contents
Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip = [IO.Compression.ZipFile]::OpenRead($Apk)
try { $entries = $zip.Entries | ForEach-Object { [pscustomobject]@{ Name = $_.FullName; Size = $_.Length; Packed = $_.CompressedLength } } } finally { $zip.Dispose() }
$libs = @($entries | Where-Object { $_.Name -match '^lib/([^/]+)/' }); $abis = @($libs | ForEach-Object { ($_.Name -split '/')[1] } | Sort-Object -Unique)
Say "Processor types" ($abis -join ", ")
foreach ($g in ($entries | Group-Object { $p = $_.Name -split '/'; if ($p.Count -gt 2 -and $p[0] -eq "assets") { "$($p[0])/$($p[1])/$($p[2])" } elseif ($p.Count -gt 1) { $p[0] } else { "(other)" } } | Sort-Object { -($_.Group | Measure-Object Packed -Sum).Sum } | Select-Object -First 6)) { Say "  $($g.Name)" ("{0:N1} MB" -f (($g.Group | Measure-Object Packed -Sum).Sum/1MB)) }

# ---- manifest
$allowed = "android.permission.INTERNET", "android.permission.ACCESS_NETWORK_STATE", "android.permission.VIBRATE"
if ($t.Aapt) {
    $b = Read-Program $t.Aapt @("dump", "badging", $Apk); $text = $b.Text
    $package = [regex]::Match($text, "package: name='([^']*)' versionCode='([^']*)' versionName='([^']*)'")
    $low = [regex]::Match($text, "(?:sdkVersion|minSdkVersion):'(\d+)'").Groups[1].Value; $high = [regex]::Match($text, "targetSdkVersion:'(\d+)'").Groups[1].Value
    $names = @{ "26" = "8.0"; "27" = "8.1"; "28" = "9"; "29" = "10"; "30" = "11"; "31" = "12"; "32" = "12L"; "33" = "13"; "34" = "14"; "35" = "15"; "36" = "16" }
    $asked = @([regex]::Matches($text, "uses-permission: name='([^']*)'") | ForEach-Object { $_.Groups[1].Value } | Sort-Object -Unique); $extra = @($asked | Where-Object { $_ -notin $allowed -and $_ -notlike "$($package.Groups[1].Value).*" })
    Say "Package" $package.Groups[1].Value
    Say "Version" "$($package.Groups[3].Value) (number $($package.Groups[2].Value))"
    Say "Needs at least" "Android $($names[$low]) (API $low), 64 bit ARM"
    Say "Made for" "Android $($names[$high]) (API $high)"
    $gl = [regex]::Match($text, "uses-gl-es: '0x([0-9a-f]+)'").Groups[1].Value; if ($gl) { $v = [Convert]::ToInt32($gl, 16); Say "OpenGL ES" ("{0}.{1}, or Vulkan" -f ($v -shr 16), ($v -band 65535)) }
    Say "Permissions" $(if ($asked) { ($asked | ForEach-Object { $_ -replace '^android\.permission\.', '' }) -join ", " } else { "none" })
    Check "package id" ($package.Groups[1].Value -eq "works.meridian.nexusascension") $package.Groups[1].Value
    Check "permissions stay within network and vibration" ($extra.Count -eq 0) ($extra -join ", ")
    Check "not a debug build" ($text -notmatch "application-debuggable")
} else { Check "aapt2.exe found, manifest read" $false }

# ---- can it be installed
Check "machine code for 64 bit ARM, nothing else" ($abis.Count -eq 1 -and $abis[0] -eq "arm64-v8a") ($abis -join ", ")
Check "contains Unity, the game code and its data" ([bool]($libs | Where-Object Name -match "libunity\.so$") -and [bool]($libs | Where-Object Name -match "libil2cpp\.so$") -and [bool]($entries | Where-Object Name -like "assets/bin/Data/*"))
Check "small enough for one file (2 GB)" ($file.Length -lt 2GB) ("{0:N0} MB" -f ($file.Length/1MB))
if ($t.Align) { $a = Read-Program $t.Align @("-c", "-P", "16", "4", $Apk); Check "aligned, also for devices with 16 KB memory pages" ($a.Code -eq 0) } else { Check "zipalign.exe found" $false }
if ($t.Signer -and $t.Java) {
    $s = Read-Program $t.Java @("-jar", $t.Signer, "verify", "--verbose", "--print-certs", $Apk); $who = [regex]::Match($s.Text, "certificate DN: (.*)").Groups[1].Value.Trim(); $print = [regex]::Match($s.Text, "certificate SHA-256 digest: ([0-9a-f]+)").Groups[1].Value
    Say "Signed by" $who; Say "Certificate" $print
    Check "signature is valid" ($s.Code -eq 0 -and $s.Text -match "Verified using v2 scheme \(APK Signature Scheme v2\): true")
    if ($who -match "CN=Android Debug|Unity") { $lines.Add("NOTE  signed with a debug key, an update from another computer will not be accepted") }
} else { Check "apksigner found" $false }
$lines.Add(""); $lines.Add("Checked: the file. Not checked here: starting, picture, speed, heat and touch on a real device.")
[IO.File]::WriteAllLines($Out, $lines, (New-Object Text.UTF8Encoding $false)); $lines | ForEach-Object { Write-Host $_ }; Write-Host "Written to $Out"
if ($script:bad) { Write-Host "$($script:bad) problems"; exit 1 }
