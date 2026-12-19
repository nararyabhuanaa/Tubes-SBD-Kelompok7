param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("load", "stress10", "stress25", "stress50", "stress100", "stress200", "stress_after")]
    [string]$Profile,

    [string]$PropOverride = "",

    [string]$JMeterBin = "C:\tools\apache-jmeter-5.6.3\bin\jmeter.bat"
)

$ErrorActionPreference = "Stop"

$JmeterDir = $PSScriptRoot
$ResultsDir = Join-Path $JmeterDir "results"
New-Item -ItemType Directory -Force -Path $ResultsDir | Out-Null

$JtlPath = Join-Path $ResultsDir "$Profile.jtl"
$ReportDir = Join-Path $ResultsDir "${Profile}_report"

if (Test-Path $JtlPath) { Remove-Item -Force $JtlPath }
if (Test-Path $ReportDir) { Remove-Item -Recurse -Force $ReportDir }

$JmxFile = Join-Path $JmeterDir "rencana.jmx"
$PropName = if ($PropOverride -ne "") { $PropOverride } elseif ($Profile -eq "stress_after") { "stress200" } else { $Profile }
$PropFile = Join-Path (Join-Path $JmeterDir "profiles") "$PropName.properties"

Write-Host "=== Menjalankan Apache JMeter Non-GUI [$Profile] (profil: $PropName) ===" -ForegroundColor Cyan
Write-Host "$JMeterBin -n -t $JmxFile -q $PropFile -l $JtlPath -e -o $ReportDir" -ForegroundColor DarkGray

& $JMeterBin -n -t $JmxFile -q $PropFile -l $JtlPath -e -o $ReportDir
if ($LASTEXITCODE -ne 0) {
    throw "JMeter gagal dengan exit code $LASTEXITCODE"
}

Write-Host ""
Write-Host "=== SELESAI [$Profile] ===" -ForegroundColor Green
Write-Host "JTL Output  : $JtlPath"
Write-Host "HTML Report : $(Join-Path $ReportDir 'index.html')"
