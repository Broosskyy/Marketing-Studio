# Tries out key.ps1 and report.ps1 with a tiny APK that is put together from an empty manifest, without Unity. Everything happens in a temporary folder.
#   .\Tools\android\selftest.ps1
$ErrorActionPreference = "Stop"
. "$PSScriptRoot\tools.ps1"
$project = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path; $t = Find-AndroidTools $project
$dir = Join-Path $project "private\android-selftest"; if (Test-Path $dir) { Remove-Item $dir -Recurse -Force }; New-Item -ItemType Directory -Force $dir | Out-Null
$script:bad = 0; function Check([string]$what, [bool]$ok) { if (-not $ok) { $script:bad++ }; Write-Host "$(if ($ok) { 'PASS' } else { 'FAIL' })  $what" }
Add-Type -AssemblyName System.IO.Compression; Add-Type -AssemblyName System.IO.Compression.FileSystem
try {
    & "$PSScriptRoot\key.ps1" -Folder $dir 6>$null
    $store = "$dir\nexus-test.keystore"; $secret = Get-Content "$dir\nexus-test.pass" -Raw; Check "a key is made" ((Test-Path $store) -and $secret.Length -gt 100)
    $stamp = (Get-Item $store).LastWriteTimeUtc; & "$PSScriptRoot\key.ps1" -Folder $dir 6>$null; Check "a second call keeps it" ((Get-Item $store).LastWriteTimeUtc -eq $stamp)
    $env:NEXUS_KEYSTORE_PASS = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR(($secret.Trim() | ConvertTo-SecureString))); Check "the stored password is long and not readable in the file" ($env:NEXUS_KEYSTORE_PASS.Length -ge 32 -and -not $secret.Contains($env:NEXUS_KEYSTORE_PASS))

    function New-Apk([string]$name, [string]$extra, [string[]]$abis, [bool]$sign) {
        $work = "$dir\$name"; New-Item -ItemType Directory -Force $work | Out-Null
        @"
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="works.meridian.nexusascension" android:versionCode="300" android:versionName="0.3.0">
  <uses-sdk android:minSdkVersion="26" android:targetSdkVersion="35"/><uses-feature android:glEsVersion="0x00030002"/>
  <uses-permission android:name="android.permission.INTERNET"/><uses-permission android:name="android.permission.VIBRATE"/>$extra
  <application android:label="Test" android:hasCode="false"/>
</manifest>
"@ | Set-Content "$work\AndroidManifest.xml" -Encoding ascii
        $jar = Get-ChildItem "$($t.Sdk)\platforms" -Recurse -Filter android.jar | Select-Object -Last 1 -ExpandProperty FullName
        $r = Read-Program $t.Aapt @("link", "-o", "$work\raw.apk", "--manifest", "$work\AndroidManifest.xml", "-I", $jar); if ($r.Code -ne 0) { throw "aapt2: $($r.Error)" }
        $zip = [IO.Compression.ZipFile]::Open("$work\raw.apk", "Update"); try { foreach ($n in (@($abis | ForEach-Object { "lib/$_/libunity.so"; "lib/$_/libil2cpp.so" })+"assets/bin/Data/data.unity3d")) { $s = $zip.CreateEntry($n, "NoCompression").Open(); $b = [Text.Encoding]::ASCII.GetBytes("nothing"); $s.Write($b, 0, $b.Length); $s.Dispose() } } finally { $zip.Dispose() }
        $null = Read-Program $t.Align @("-f", "-P", "16", "4", "$work\raw.apk", "$work\test.apk")
        if ($sign) { $r = Read-Program $t.Java @("-jar", $t.Signer, "sign", "--ks", $store, "--ks-key-alias", "nexus", "--ks-pass", "env:NEXUS_KEYSTORE_PASS", "$work\test.apk"); if ($r.Code -ne 0) { throw "apksigner: $($r.Error)" } }
        "$work\test.apk"
    }
    function Report([string]$apk) { $p = Start-Process powershell -ArgumentList "-NoProfile", "-File", "`"$PSScriptRoot\report.ps1`"", "-Apk", "`"$apk`"" -Wait -PassThru -WindowStyle Hidden; [pscustomobject]@{ Code = $p.ExitCode; Text = (Get-Content ([IO.Path]::ChangeExtension($apk, ".txt")) -Raw -ErrorAction SilentlyContinue) } }
    $good = Report (New-Apk "good" "" @("arm64-v8a") $true); Check "a correct file passes" ($good.Code -eq 0 -and $good.Text -match "0\.2\.4 \(number 204\)" -and $good.Text -match "Android 8\.0"); if ($good.Code) { Write-Host $good.Text }
    $r = Report (New-Apk "camera" '<uses-permission android:name="android.permission.CAMERA"/>' @("arm64-v8a") $true); Check "a permission nobody asked for is found" ($r.Code -eq 1 -and $r.Text -match "FAIL  permissions.*CAMERA")
    $r = Report (New-Apk "old" "" @("arm64-v8a", "armeabi-v7a") $true); Check "a second processor type is found" ($r.Code -eq 1 -and $r.Text -match "FAIL  machine code")
    $r = Report (New-Apk "unsigned" "" @("arm64-v8a") $false); Check "a missing signature is found" ($r.Code -eq 1 -and $r.Text -match "FAIL  signature")
    Write-Host ""; Write-Host $good.Text
}
finally { $env:NEXUS_KEYSTORE_PASS = $null; Remove-Item $dir -Recurse -Force -ErrorAction SilentlyContinue }
if ($script:bad) { exit 1 }
