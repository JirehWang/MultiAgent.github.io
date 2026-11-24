$ErrorActionPreference = 'Stop'
$skillRoot = Split-Path -Parent $PSScriptRoot
$repoRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..\..\..')).Path
$validator = Join-Path $repoRoot '.codex\skills\.system\skill-creator\scripts\quick_validate.py'
Set-Location -LiteralPath $skillRoot

python -m py_compile .\scripts\query-mail-report.py .\scripts\report-mail-kpis.py
python $validator $skillRoot
python .\scripts\query-mail-report.py --help | Out-Null
python .\scripts\report-mail-kpis.py --help | Out-Null
