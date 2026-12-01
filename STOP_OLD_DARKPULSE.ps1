$ErrorActionPreference = 'SilentlyContinue'
# Stop only Python processes running a DarkPulse backend entry point, including older extracted builds.
$targets = Get-CimInstance Win32_Process | Where-Object {
    $_.CommandLine -and
    $_.CommandLine -match '(?i)DarkPulse' -and
    $_.CommandLine -match '(?i)backend[\\/]app\.py'
}
foreach ($proc in $targets) {
    if ($proc.ProcessId -ne $PID) {
        Stop-Process -Id $proc.ProcessId -Force -ErrorAction SilentlyContinue
    }
}
Start-Sleep -Seconds 2
