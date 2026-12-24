# Creates the test key that signs the APK, once per computer. Android only accepts an update that carries the same key.
#   .\Tools\android\key.ps1                    creates private\android\nexus-test.keystore, if there is none
# The folder "private" is ignored by Git. The password is random, it is never shown and never on a command line. It is stored encrypted
# for the signed-in Windows account (DPAPI), other accounts and other computers cannot read it.
# This is a key for tests. A key for a shop belongs to the owner and has to be kept safe by them.
param([string]$Folder = "")
$ErrorActionPreference = "Stop"
. "$PSScriptRoot\tools.ps1"
$project = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
if (-not $Folder) { $Folder = Join-Path $project "private\android" }
$store = Join-Path $Folder "nexus-test.keystore"; $secret = Join-Path $Folder "nexus-test.pass"
if ((Test-Path $store) -and (Test-Path $secret)) { Write-Host "Key is there: $store"; return }
if ((Test-Path $store) -or (Test-Path $secret)) { throw "Only one of the two key files is there ($Folder). Nothing was changed. Without its partner a file is useless, move it away first." }

$tools = Find-AndroidTools $project
if (-not $tools.Keytool) { throw "keytool.exe was not found. It comes with the OpenJDK of the Unity module or with a JDK 17." }
New-Item -ItemType Directory -Force $Folder | Out-Null
$git = Get-Command git -ErrorAction SilentlyContinue
if ($git) { & $git.Source -C $project check-ignore -q $store; if ($LASTEXITCODE -ne 0) { throw "$store is not ignored by Git. A key must never be stored there." } }

$bytes = New-Object byte[] 30; $random = [System.Security.Cryptography.RandomNumberGenerator]::Create(); $random.GetBytes($bytes); $random.Dispose()
$env:NEXUS_NEW_KEY = [Convert]::ToBase64String($bytes) -replace '[^A-Za-z0-9]', 'x'
try {
    $r = Read-Program $tools.Keytool @("-genkeypair", "-keystore", $store, "-storetype", "PKCS12", "-alias", "nexus", "-keyalg", "RSA", "-keysize", "3072", "-validity", "10000", "-dname", "CN=Nexus Ascension Test, O=Meridian Works", "-storepass:env", "NEXUS_NEW_KEY", "-keypass:env", "NEXUS_NEW_KEY")
    if ($r.Code -ne 0 -or -not (Test-Path $store)) { throw "keytool failed with code $($r.Code)" }
    ConvertTo-SecureString $env:NEXUS_NEW_KEY -AsPlainText -Force | ConvertFrom-SecureString | Set-Content $secret -Encoding ascii
}
catch { Remove-Item $store, $secret -ErrorAction SilentlyContinue; throw }
finally { $env:NEXUS_NEW_KEY = $null; [Array]::Clear($bytes, 0, $bytes.Length) }
Write-Host "New test key: $store"
Write-Host "Keep both files of this folder. Without them the next APK cannot replace the installed one, the game would have to be uninstalled first."
