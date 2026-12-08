# token-floor-1207 merge (run from E:\사업\##금동한\코덱스저장소 in the user's own PowerShell)
$ErrorActionPreference = 'Stop'
$main = (Get-Location).Path
$wt = Join-Path $main '.claude\worktrees\token-floor'
function Get-Sha($p) { (Get-FileHash -Algorithm SHA256 $p).Hash.ToLower() }
if ((Get-Sha (Join-Path $main 'CLAUDE.md')) -ne '5239f2e9b034a942fff57c102beb6b286b17af7632c1a9c923c5a6c29dd385ff') { throw 'main CLAUDE.md changed - stop' }
if ((Get-Sha (Join-Path $wt 'CLAUDE.md')) -ne '0b584d372cee2fa91e88e1dbfab84cb1410b06c4775391112c940648f3e4e29a') { throw 'worktree CLAUDE.md hash mismatch - stop' }
Copy-Item (Join-Path $wt 'CLAUDE.md') (Join-Path $main 'CLAUDE.md') -Force
Copy-Item (Join-Path $wt 'docs\claude\token-floor-1207-report.md') (Join-Path $main 'docs\claude\token-floor-1207-report.md') -Force
if ((Get-Sha (Join-Path $main 'CLAUDE.md')) -ne '0b584d372cee2fa91e88e1dbfab84cb1410b06c4775391112c940648f3e4e29a') { throw 'copy hash mismatch' }
git add CLAUDE.md docs/claude/token-floor-1207-report.md docs/claude/token-floor-1207-judge-report.md
git commit -m "docs(rules): CLAUDE.md effort and fallback wording (token-floor-1207, manual route, Judge PASS)" -m "Fable 5.1+/Opus 5.5/Sonnet 5.5/Haiku 5.5 keep cache on /effort with subscription or API key; automatic fallback counts as a model switch. No authority change."
git log -1 --format='%h %s'
