param([string]$Executable = "$PSScriptRoot\..\build\SalvageWorld.exe")
$ErrorActionPreference = 'Stop'
$env:SALVAGE_RESULTS = (New-Item -ItemType Directory -Force -Path "$PWD\results").FullName
Get-CimInstance Win32_VideoController | Select-Object Name,DriverVersion | ConvertTo-Json | Set-Content "$env:SALVAGE_RESULTS\adapter.json"
foreach ($Profile in 'High','Ultra') {
    foreach ($Scenario in 'bots','physics') {
        foreach ($Count in 10,50,100) {
            $Params = "--resolution 1920x1080 --windowed -- --bench $Scenario $Count $Profile"
            $Process = Start-Process -FilePath $Executable -ArgumentList $Params -PassThru
            $Peak = 0
            while (!$Process.HasExited) {
                $Process.Refresh()
                $Peak = [Math]::Max([long]$Peak,[long]$Process.PeakWorkingSet64)
                Start-Sleep -Milliseconds 200
            }
            if ($Process.ExitCode -ne 0) { throw "Benchmark failed $Params" }
            $Path = "$env:SALVAGE_RESULTS\Windows-$Profile-$Scenario-$Count.json"
            $Data = Get-Content -Raw -Path $Path | ConvertFrom-Json
            $Data.peak_rss_bytes = $Peak
            $Data | ConvertTo-Json -Depth 4 | Set-Content -Path $Path
        }
    }
}
