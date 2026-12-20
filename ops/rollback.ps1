# 慧学平台回退脚本：将部署目录恢复到指定版本的归档制品。
# 用法：./rollback.ps1 -Version 2.0.0
param(
    [Parameter(Mandatory = $true)]
    [string]$Version
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$artifactPath = Join-Path $repoRoot "dist\huixue-v$Version.zip"
$deployDir = Join-Path $repoRoot 'deploy'

if (-not (Test-Path $artifactPath)) {
    throw "未找到版本 $Version 的制品：$artifactPath"
}

$sw = [System.Diagnostics.Stopwatch]::StartNew()
if (Test-Path $deployDir) { Remove-Item $deployDir -Recurse -Force }
New-Item -ItemType Directory -Path $deployDir | Out-Null
Expand-Archive -Path $artifactPath -DestinationPath $deployDir
$sw.Stop()

$logLine = "[{0}] 已回退到版本 {1}，耗时 {2} 秒" -f `
    (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $Version, $sw.Elapsed.TotalSeconds
Add-Content -Path (Join-Path $repoRoot 'dist\rollback.log') -Value $logLine
Write-Host $logLine -ForegroundColor Yellow
if ($sw.Elapsed.TotalMinutes -le 30) {
    Write-Host '满足 30 分钟内回退要求。' -ForegroundColor Green
}
