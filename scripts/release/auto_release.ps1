# 统一 UTF8，避免 GitHub tag 中文乱码
param(
    [switch]$DryRun
)
[Console]::InputEncoding = [System.Text.Encoding]::UTF8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [Console]::OutputEncoding

$repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Push-Location $repo
try {
    $arguments = @("run", "--locked", "python", "scripts/release/auto_release.py")
    if ($DryRun) { $arguments += "--dry-run" }
    & uv @arguments
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
