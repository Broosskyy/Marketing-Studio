# Finds the Android tools that are already on this computer. Dot-source it: . "$PSScriptRoot\tools.ps1". Nothing is downloaded or changed.
function Find-First([string[]]$places) { $places | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1 }
function Find-Newest([string]$folder, [string]$filter = "*") { Get-ChildItem $folder -Directory -Filter $filter -ErrorAction SilentlyContinue | Sort-Object { try { [version]($_.Name -replace '[^0-9.]', '') } catch { [version]"0.0" } } | Select-Object -Last 1 -ExpandProperty FullName }

# Unity's own module folder. $null while the module is missing.
function Find-Module([string]$editor) { $dir = Join-Path (Split-Path $editor) "Data\PlaybackEngines\AndroidPlayer"; if (Test-Path $dir) { $dir } }

# SDK, NDK and JDK: a value from outside wins, then the ones Unity brought along, then the ones of Android Studio and of this project.
function Find-AndroidTools([string]$project, [string]$editor = "") {
    $module = if ($editor) { Find-Module $editor }
    $sdk = Find-First @($env:NEXUS_ANDROID_SDK, $(if ($module) { "$module\SDK" }), "$env:LOCALAPPDATA\Android\Sdk", $env:ANDROID_HOME)
    $ndk = Find-First @($env:NEXUS_ANDROID_NDK, $(if ($module) { "$module\NDK" }), (Find-Newest (Join-Path $project ".pipeline\ndk")), (Find-Newest "$sdk\ndk" "27.2*"))
    $jdk = Find-First @($env:NEXUS_ANDROID_JDK, $(if ($module) { "$module\OpenJDK" }), (Find-Newest "$env:ProgramFiles\Microsoft" "jdk-17*"), $env:JAVA_HOME)
    $build = if ($sdk) { Find-Newest "$sdk\build-tools" }
    [pscustomobject]@{ Module = $module; Sdk = $sdk; Ndk = $ndk; Jdk = $jdk; BuildTools = $build; Aapt = Find-First @("$build\aapt2.exe"); Signer = Find-First @("$build\lib\apksigner.jar"); Align = Find-First @("$build\zipalign.exe"); Adb = Find-First @("$sdk\platform-tools\adb.exe"); Keytool = Find-First @("$jdk\bin\keytool.exe"); Java = Find-First @("$jdk\bin\java.exe") }
}

# Runs a program and returns its output as text. Windows PowerShell would turn lines on the error channel into exceptions otherwise.
function Read-Program([string]$file, [string[]]$arguments) {
    $info = New-Object System.Diagnostics.ProcessStartInfo $file; $info.Arguments = ($arguments | ForEach-Object { if ($_ -match '[\s"]') { '"'+($_ -replace '"', '\"')+'"' } else { $_ } }) -join ' '
    $info.UseShellExecute = $false; $info.RedirectStandardOutput = $true; $info.RedirectStandardError = $true; $info.CreateNoWindow = $true; $info.StandardOutputEncoding = [Text.Encoding]::UTF8
    $p = [System.Diagnostics.Process]::Start($info); $err = $p.StandardError.ReadToEndAsync(); $out = $p.StandardOutput.ReadToEnd(); $p.WaitForExit()
    [pscustomobject]@{ Code = $p.ExitCode; Text = $out; Error = $err.Result }
}
