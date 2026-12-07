#!/usr/bin/env bash
# Unattended daily job hunt for Mac/Linux. Schedule it with cron (see README.md), or run it by hand.
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root" || exit 1
mkdir -p automation/logs automation/runs digests
log="automation/logs/run_$(date +%Y-%m-%d_%H%M).log"

# cron starts with a bare PATH: add the usual places claude and python live.
export PATH="$HOME/.local/bin:$HOME/.claude/local:/opt/homebrew/bin:/usr/local/bin:$PATH"
# The instructions call `python`; many Macs only have `python3`.
if ! command -v python >/dev/null && command -v python3 >/dev/null; then
  shim="$(mktemp -d)"; ln -s "$(command -v python3)" "$shim/python"; export PATH="$shim:$PATH"
fi

allowed=(
  Skill Read Write Edit Glob Grep ToolSearch WebSearch WebFetch
  "Bash(python:*)" "Bash(date:*)" "Bash(ls:*)" "Bash(mkdir:*)" "Bash(cd:*)"
  mcp__claude_ai_Indeed__search_jobs mcp__claude_ai_Indeed__get_job_details
  mcp__claude_ai_Gmail__create_draft mcp__claude_ai_Gmail__search_threads mcp__claude_ai_Gmail__get_thread
  mcp__claude_ai_Gmail__send_message  # follow-ups only; the prompt restricts recipients to tracker.py due
)
denied=(
  mcp__claude_ai_Gmail__reply mcp__claude_ai_Gmail__forward mcp__claude_ai_Gmail__update_draft
  mcp__claude_ai_Gmail__trash_message mcp__claude_ai_Gmail__trash_thread
)

echo "=== run started $(date +%Y-%m-%dT%H:%M:%S) ===" > "$log"
claude -p --allowedTools "${allowed[@]}" --disallowedTools "${denied[@]}" --output-format text \
  < automation/daily_job_hunt.md >> "$log" 2>&1
rc=$?
echo "=== run finished $(date +%Y-%m-%dT%H:%M:%S) exit=$rc ===" >> "$log"
