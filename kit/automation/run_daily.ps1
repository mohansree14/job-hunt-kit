# Unattended daily job hunt. Schedule it with the command in README.md, or run it by hand.
$ErrorActionPreference = "Continue"
$root = Split-Path $PSScriptRoot -Parent
Set-Location $root
New-Item -ItemType Directory -Force "$root\automation\logs", "$root\automation\runs", "$root\digests" | Out-Null
$log = "$root\automation\logs\run_$(Get-Date -Format yyyy-MM-dd_HHmm).log"

$allowed = @(
  "Skill", "Read", "Write", "Edit", "Glob", "Grep", "ToolSearch", "WebSearch", "WebFetch",
  "Bash(python:*)", "Bash(date:*)", "Bash(ls:*)", "Bash(mkdir:*)", "Bash(cd:*)",
  "mcp__claude_ai_Indeed__search_jobs", "mcp__claude_ai_Indeed__get_job_details",
  "mcp__claude_ai_Gmail__create_draft", "mcp__claude_ai_Gmail__search_threads", "mcp__claude_ai_Gmail__get_thread",
  "mcp__claude_ai_Gmail__send_message"  # follow-ups only; the prompt restricts recipients to tracker.py due
)
$denied = @(
  "mcp__claude_ai_Gmail__reply", "mcp__claude_ai_Gmail__forward", "mcp__claude_ai_Gmail__update_draft",
  "mcp__claude_ai_Gmail__trash_message", "mcp__claude_ai_Gmail__trash_thread", "PowerShell"
)

"=== run started $(Get-Date -Format s) ===" | Out-File $log -Encoding utf8
# Prompt goes via stdin: PS 5.1 mangles quotes in long native arguments.
$OutputEncoding = New-Object System.Text.UTF8Encoding $false
Get-Content "$root\automation\daily_job_hunt.md" -Raw -Encoding UTF8 |
  claude -p --allowedTools $allowed --disallowedTools $denied --output-format text *>> $log
"=== run finished $(Get-Date -Format s) exit=$LASTEXITCODE ===" | Out-File $log -Append -Encoding utf8
