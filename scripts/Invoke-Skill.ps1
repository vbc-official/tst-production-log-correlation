<#
.SYNOPSIS
PowerShell runner for standalone skill repository tst-production-log-correlation.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/tst-production-log-correlation'
)

$ErrorActionPreference = 'Stop'
$SkillId = '123'
$SkillSlug = 'tst-production-log-correlation'
$RepoUrl = 'https://github.com/vbc-official/tst-production-log-correlation.git'

$RequiredInputs = @(
    @{ Field = 'Anchor Identifier'; Detail = '`trace_id`, `request_id`, `order_id`, `job_id`, or exact UTC timestamp window.' },
    @{ Field = 'Service Topology'; Detail = 'Ingress gateway, downstream services, queues, and DB involved in the flow.' },
    @{ Field = 'Log/Trace Store'; Detail = 'Query interface (Grafana Loki, Datadog, CloudWatch, OpenTelemetry/Jaeger, or log files).' },
    @{ Field = 'Symptom'; Detail = 'HTTP status, timeout, or data mismatch reported.' }
)
$Checklist = @(
    'Correlated chronological hop-by-hop timeline for the failing request.',
    'Identified failing service/query and comparison with a healthy trace.',
    'List of any correlation-ID propagation or structured-logging gaps.',
    'Verified zero PII/secret exposure in newly added log fields.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Tracing Production Failures Across Distributed Logs and Request IDs'
            Category = 'Testing, Debugging & Quality'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
