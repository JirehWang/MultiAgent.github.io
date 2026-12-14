[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$failures = New-Object System.Collections.Generic.List[string]

function Add-Failure {
    param([string]$Message)
    $failures.Add($Message)
}

function Test-RepositoryReference {
    param(
        [string]$Reference,
        [string]$Label
    )

    if ([string]::IsNullOrWhiteSpace($Reference)) {
        return
    }

    $normalized = $Reference -replace '/', '\\'
    if (-not $normalized.StartsWith('.codex\', [System.StringComparison]::OrdinalIgnoreCase)) {
        Add-Failure "Non-repository capability reference ($Label): $Reference"
        return
    }
    if ([System.IO.Path]::IsPathRooted($normalized) -or $normalized -match '(^|\\)\.\.?($|\\)') {
        Add-Failure "Absolute or traversing capability reference ($Label): $Reference"
        return
    }

    $fullPath = [System.IO.Path]::GetFullPath((Join-Path $repoRoot $normalized))
    $repoPrefix = [System.IO.Path]::GetFullPath($repoRoot).TrimEnd('\') + '\'
    if (-not $fullPath.StartsWith($repoPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        Add-Failure "Capability reference escapes repository ($Label): $Reference"
        return
    }
    if (-not (Test-Path -LiteralPath $fullPath)) {
        Add-Failure "Missing capability reference ($Label): $Reference"
        return
    }

    $cursor = $fullPath
    while ($cursor.StartsWith($repoPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        if (Test-Path -LiteralPath $cursor) {
            $item = Get-Item -LiteralPath $cursor -Force
            if (($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
                Add-Failure "Capability reference crosses a reparse point ($Label): $Reference"
                return
            }
        }
        $cursor = Split-Path -Parent $cursor
    }
}

$required = @(
    '.codex\agents',
    '.codex\skills\using-superpowers\SKILL.md',
    '.codex\skills\using-superpowers\agent-routing-rules.yaml',
    '.codex\skills\model-routing\model-registry.json',
    '.codex\skills\model-routing\scripts\resolve_model.py',
    '.codex\capabilities\registry.json',
    '.codex\capabilities\sync-policy.json',
    '.codex\capabilities\scripts\Test-CapabilitySync.ps1',
    '.codex\global-agent-map\global-agent-skill-relationship-map.json',
    'docs\ANTIGRAVITY-LANDING.md'
)
foreach ($relative in $required) {
    if (-not (Test-Path -LiteralPath (Join-Path $repoRoot $relative))) {
        Add-Failure "Missing required path: $relative"
    }
}

$capabilityRoot = Join-Path $repoRoot '.codex\capabilities'
$jsonFiles = Get-ChildItem -LiteralPath $capabilityRoot -Filter '*.json' -File -Recurse
foreach ($file in $jsonFiles) {
    try {
        $null = Get-Content -LiteralPath $file.FullName -Raw -Encoding UTF8 | ConvertFrom-Json
    }
    catch {
        Add-Failure "Invalid JSON: $($file.FullName): $($_.Exception.Message)"
    }
}

$registryPath = Join-Path $capabilityRoot 'registry.json'
$policyPath = Join-Path $capabilityRoot 'sync-policy.json'
$registry = Get-Content -LiteralPath $registryPath -Raw -Encoding UTF8 | ConvertFrom-Json
$policy = Get-Content -LiteralPath $policyPath -Raw -Encoding UTF8 | ConvertFrom-Json

if ($registry.path_base -ne 'repository_root') {
    Add-Failure 'Capability registry path_base must be repository_root.'
}
if ($registry.root -ne '.codex/capabilities') {
    Add-Failure 'Capability registry root must point to .codex/capabilities.'
}
if ($registry.cloud_scope -ne 'daily-only') {
    Add-Failure 'Capability registry cloud_scope must be daily-only.'
}
if ($policy.categories.company.sync -ne 'manual-approval-required') {
    Add-Failure 'Company capabilities must require manual approval.'
}
if ($policy.categories.daily.sync -ne 'default-cloud-sync') {
    Add-Failure 'Daily capabilities must use the default cloud-sync policy.'
}

$registryIds = @{}
$categoryCounts = @{ company = 0; daily = 0 }
foreach ($capability in $registry.capabilities) {
    $id = [string]$capability.id
    if ($registryIds.ContainsKey($id)) {
        Add-Failure "Duplicate capability ID: $id"
    }
    $registryIds[$id] = $true
    if ($categoryCounts.ContainsKey([string]$capability.category)) {
        $categoryCounts[[string]$capability.category]++
    }
    else {
        Add-Failure "Unknown capability category: $id ($($capability.category))"
    }

    $policyEntry = $policy.capabilities.PSObject.Properties[$id]
    if ($null -eq $policyEntry) {
        Add-Failure "Capability missing from sync policy: $id"
    }
    elseif ([string]$policyEntry.Value -ne [string]$capability.category) {
        Add-Failure "Capability category disagrees with sync policy: $id"
    }

    $categoryPolicy = $policy.categories.PSObject.Properties[[string]$capability.category]
    if ($null -eq $categoryPolicy -or [string]$capability.sync_policy -ne [string]$categoryPolicy.Value.sync) {
        Add-Failure "Capability sync_policy disagrees with category policy: $id"
    }

    Test-RepositoryReference -Reference ([string]$capability.path) -Label "$id.path"
    foreach ($field in @('skills', 'docs', 'assets')) {
        foreach ($reference in @($capability.$field)) {
            if ($reference -is [string]) {
                Test-RepositoryReference -Reference $reference -Label "$id.$field"
            }
        }
    }
    foreach ($field in @('entry_skills', 'router_asset', 'router_doc')) {
        $references = @($capability.dispatch.$field)
        foreach ($reference in $references) {
            if ($reference -is [string]) {
                Test-RepositoryReference -Reference $reference -Label "$id.dispatch.$field"
            }
        }
    }
}

foreach ($property in $policy.capabilities.PSObject.Properties) {
    if (-not $registryIds.ContainsKey($property.Name)) {
        Add-Failure "Sync policy contains an unregistered capability: $($property.Name)"
    }
}
if ($registry.capabilities.Count -ne 4 -or $categoryCounts.company -ne 0 -or $categoryCounts.daily -ne 4) {
    Add-Failure "Expected four daily capabilities and no company capability packages; found $($registry.capabilities.Count) total."
}

$gatePath = Join-Path $capabilityRoot 'scripts\Test-CapabilitySync.ps1'
$gateText = Get-Content -LiteralPath $gatePath -Raw -Encoding UTF8
if ($gateText -notmatch '\$Context' -or $gateText -notmatch 'ValidateSet' -or $gateText -notmatch 'unknownCapabilities') {
    Add-Failure 'Capability sync gate must require an explicit context and block unknown capability IDs.'
}

$mapPath = Join-Path $repoRoot '.codex\global-agent-map\global-agent-skill-relationship-map.json'
$map = Get-Content -LiteralPath $mapPath -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($reference in @($map.source_roots) + @($map.key_routing_files) + @($map.primary_files)) {
    Test-RepositoryReference -Reference ([string]$reference) -Label 'global-agent-map'
}
foreach ($field in @('execution_policy', 'validation_policy', 'validation_tier_normalization', 'model_registry', 'model_resolution')) {
    $value = [string]$map.routing_layers.$field
    $reference = ($value -split '#', 2)[0]
    Test-RepositoryReference -Reference $reference -Label "global-agent-map.routing_layers.$field"
}
if (-not $map.routing_layers.direct_execution -or -not $map.routing_layers.model_effort_policy) {
    Add-Failure 'Relationship map is missing direct execution or model-effort policy.'
}
foreach ($agentName in $map.agent_families.PSObject.Properties.Name) {
    $agentPath = Join-Path $repoRoot (".codex\agents\{0}.toml" -f $agentName)
    if (-not (Test-Path -LiteralPath $agentPath -PathType Leaf)) {
        Add-Failure "Relationship map agent profile is missing: $agentName"
    }
}

$forbiddenPatterns = @(
    '(^|/)(auth\.json|history\.jsonl)$',
    '\.sqlite(-shm|-wal)?$',
    '(^|/)(sessions|logs?|attachments|cache|tmp|scratch|outputs|intermediate_json|__pycache__)/',
    '(^|/)\.env($|\.)',
    '\.(xlsx|xls|pyc)$',
    '\.bak-',
    '^\.codex/(skills|specialist-library)/reverse-skill/reports/'
)
$tracked = @(git -C $repoRoot ls-files --cached)
$untracked = @(git -C $repoRoot ls-files --others --exclude-standard)
$allPaths = @($tracked + $untracked | Sort-Object -Unique)
foreach ($path in $allPaths) {
    $normalizedPath = $path -replace '\\', '/'
    foreach ($pattern in $forbiddenPatterns) {
        if ($normalizedPath -match $pattern) {
            Add-Failure "Forbidden repository artifact: $path"
            break
        }
    }
}

$forbiddenRoots = @(
    ('D:' + '\Codex Global'),
    ('D:' + '/Codex Global'),
    ('D:' + '\py\mailsending'),
    ('D:' + '/py/mailsending'),
    ('C:' + '\Users\' + '105221'),
    ('C:' + '/Users/' + '105221'),
    ('D:' + '\py\git-hooks')
)
$textExtensions = @('.md', '.toml', '.yaml', '.yml', '.json', '.ps1', '.psm1', '.psd1', '.py', '.sh', '.txt', '.xml', '.html', '.js', '.ts', '.ini')
foreach ($path in $allPaths) {
    $extension = [System.IO.Path]::GetExtension($path).ToLowerInvariant()
    if ($extension -notin $textExtensions) {
        continue
    }
    $absolutePath = Join-Path $repoRoot $path
    if (-not (Test-Path -LiteralPath $absolutePath -PathType Leaf)) {
        continue
    }
    try {
        $content = [System.IO.File]::ReadAllText($absolutePath)
    }
    catch {
        continue
    }
    foreach ($forbiddenRoot in $forbiddenRoots) {
        if ($content.IndexOf($forbiddenRoot, [System.StringComparison]::OrdinalIgnoreCase) -ge 0) {
            Add-Failure "Machine-specific path reference remains in $path"
        }
    }
}

$skillRoot = Join-Path $repoRoot '.codex/skills'
$skillEntries = @(Get-ChildItem -LiteralPath $skillRoot -Directory -Force |
    Where-Object { $_.Name -ne '.system' -and (Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') -PathType Leaf) })
$skillCount = $skillEntries.Count
foreach ($file in Get-ChildItem -LiteralPath $skillRoot -Filter 'SKILL.md' -File -Recurse -Force) {
    if ($file.Directory.Parent.FullName -ne $skillRoot -and $file.FullName -notlike "$(Join-Path $skillRoot '.system')*") {
        Add-Failure "Nested skill entry should be a guide or profile: $file"
    }
}
foreach ($reference in @('.codex/specialist-library/reverse-skill/README_AI.md', '.codex/specialist-library/reverse-skill/skills/SKILL.md', '.codex/skills/architecture-review/GUIDE.md')) {
    Test-RepositoryReference -Reference $reference -Label 'on-demand reference'
}
$agentCount = (Get-ChildItem -LiteralPath (Join-Path $repoRoot '.codex\agents') -Filter '*.toml' -File).Count
if ($failures.Count -gt 0) {
    $failures | ForEach-Object { Write-Error $_ }
    exit 1
}

Write-Output 'VERIFY_OK'
Write-Output "agents=$agentCount"
Write-Output "skills=$skillCount"
Write-Output "capability_json=$($jsonFiles.Count)"
Write-Output "capabilities=$($registry.capabilities.Count)"
Write-Output 'machine_specific_paths=0'
Write-Output 'forbidden_repository_artifacts=0'
