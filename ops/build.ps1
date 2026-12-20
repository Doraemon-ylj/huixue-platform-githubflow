# 慧学平台构建脚本：运行单元测试 -> 打包全栈制品 -> 写入构建信息。
# 用法：./build.ps1 -Version 2.0.0
param(
    [Parameter(Mandatory = $true)]
    [string]$Version
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$distDir = Join-Path $repoRoot 'dist'
$artifactName = "huixue-v$Version.zip"
$artifactPath = Join-Path $distDir $artifactName

Write-Host '[1/4] 运行后端单元测试...'
Push-Location (Join-Path $repoRoot 'backend')
python -m pytest -q
if ($LASTEXITCODE -ne 0) {
    Pop-Location
    throw '单元测试未通过，终止构建'
}
Pop-Location

Write-Host '[2/4] 准备构建目录...'
if (Test-Path $distDir) { Remove-Item $distDir -Recurse -Force }
New-Item -ItemType Directory -Path $distDir | Out-Null
$stageDir = Join-Path $distDir "huixue-v$Version"
New-Item -ItemType Directory -Path $stageDir | Out-Null
Copy-Item (Join-Path $repoRoot 'backend') (Join-Path $stageDir 'backend') -Recurse
Copy-Item (Join-Path $repoRoot 'web') (Join-Path $stageDir 'web') -Recurse
Copy-Item (Join-Path $repoRoot 'mobile') (Join-Path $stageDir 'mobile') -Recurse
Get-ChildItem $stageDir -Recurse -Directory -Filter '__pycache__' | Remove-Item -Recurse -Force

Write-Host '[3/4] 写入构建信息（保证构建来源可追溯）...'
$commitHash = git -C $repoRoot rev-parse HEAD
$buildInfo = @"
产品：慧学课程与考试服务平台
版本：$Version
源码提交：$commitHash
构建时间：$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz')
构建主机：$env:COMPUTERNAME
Python：$(python --version)
"@
$buildInfo | Set-Content (Join-Path $stageDir 'build-info.txt') -Encoding UTF8

Write-Host '[4/4] 压缩制品...'
Compress-Archive -Path "$stageDir\*" -DestinationPath $artifactPath
Remove-Item $stageDir -Recurse -Force
Write-Host "构建完成：$artifactPath" -ForegroundColor Green
