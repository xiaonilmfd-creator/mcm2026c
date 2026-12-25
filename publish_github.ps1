param([string]$RepositoryName='mcm2026c-data-with-the-stars',[switch]$Private)
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$gitApplication=(Get-Command git -CommandType Application).Source
# Scope repository trust to this invocation; never change global safe.directory.
function git {
  $pipelineInput=@($input)
  if ($pipelineInput.Count) { $pipelineInput | & $gitApplication -c "safe.directory=$PSScriptRoot" @args }
  else { & $gitApplication -c "safe.directory=$PSScriptRoot" @args }
}
if ($RepositoryName -notmatch '^[A-Za-z0-9_.-]+$') { throw 'Invalid repository name.' }
if (-not (Test-Path 'reports/solution_en.pdf')) { throw 'Build reports first.' }
# Git handles authentication. Never print or persist the returned token.
$nl=[Environment]::NewLine
$credentialLines = ('protocol=https'+$nl+'host=github.com'+$nl+$nl) | git credential fill
if ($LASTEXITCODE -ne 0) { throw 'GitHub authentication unavailable. Run git credential-manager github login --device in your own terminal, then rerun this script.' }
$credential=@{}
foreach ($line in $credentialLines) { if ($line -match '^([^=]+)=(.*)$') { $credential[$Matches[1]]=$Matches[2] } }
if (-not $credential.password) { throw 'No GitHub credential returned.' }
$headers=@{Authorization="Bearer $($credential.password)"; 'User-Agent'='mcm2026c-publisher'; Accept='application/vnd.github+json'}
$user=Invoke-RestMethod -Uri 'https://api.github.com/user' -Headers $headers
$owner=$user.login
$remote="https://github.com/$owner/$RepositoryName.git"
if (-not (Test-Path '.git')) { git init -b main; if ($LASTEXITCODE -ne 0) { throw 'git init failed' } }
$configured=git config --local user.name
if (-not $configured) { git config --local user.name $owner }
$configuredEmail=git config --local user.email
if (-not $configuredEmail) { git config --local user.email "$owner@users.noreply.github.com" }
git add -- .
if ($LASTEXITCODE -ne 0) { throw 'git add failed' }
git diff --cached --quiet
if ($LASTEXITCODE -eq 1) { git commit -m 'Complete reproducible 2026 MCM C analysis and reports'; if ($LASTEXITCODE -ne 0) { throw 'git commit failed' } }
try {
  $repo=Invoke-RestMethod -Uri "https://api.github.com/repos/$owner/$RepositoryName" -Headers $headers
} catch {
  if ($_.Exception.Response.StatusCode.value__ -ne 404) { throw }
  $payload=@{name=$RepositoryName; private=[bool]$Private; description='2026 MCM C: partial identification, voting-rule scenarios, reproducible results and reports'; auto_init=$false} | ConvertTo-Json
  $repo=Invoke-RestMethod -Method Post -Uri 'https://api.github.com/user/repos' -Headers $headers -Body $payload -ContentType 'application/json'
}
$remoteNames=@(git remote)
if ($LASTEXITCODE -ne 0) { throw 'Unable to list repository remotes.' }
$existing=$null
if ($remoteNames -contains 'origin') {
  $existing=git remote get-url origin
  if ($LASTEXITCODE -ne 0) { throw 'Unable to read existing origin URL.' }
}
if ($existing -and $existing -ne $remote) { throw "Existing origin differs from requested repository; refusing to replace it: $existing" }
if (-not $existing) {
  git remote add origin $remote
  if ($LASTEXITCODE -ne 0) { throw 'Unable to add origin remote.' }
}
git push -u origin HEAD:main
if ($LASTEXITCODE -ne 0) { throw 'Push failed. Existing remote history is preserved; no force push was attempted.' }
$head=git rev-parse HEAD
$remoteHead=git ls-remote origin refs/heads/main
if (-not ($remoteHead -match "^$head")) { throw 'Remote commit verification failed.' }
$receipt=@{url=$repo.html_url; commit=$head; verified_at_utc=[DateTime]::UtcNow.ToString('o')} | ConvertTo-Json
$receipt | Set-Content -LiteralPath 'publication_receipt.json' -Encoding utf8
Write-Output "Published and verified: $($repo.html_url)"
$credential.Clear(); $headers.Clear()
