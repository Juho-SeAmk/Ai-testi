param(
    [string]$Branch = "projekti",
    [switch]$Draft,
    [switch]$AutoYes
)

function Abort([string]$msg){ Write-Host $msg -ForegroundColor Red; exit 1 }

Write-Host "Release helper: branch=$Branch, draft=$($Draft.IsPresent)"

# Activate venv if present
if (Test-Path ".venv\Scripts\Activate.ps1") {
    Write-Host 'Activating virtualenv...'
    . .venv\Scripts\Activate.ps1
} else {
    Write-Host 'Virtualenv activation script not found (.venv\Scripts\Activate.ps1). Ensure venv is active if needed.' -ForegroundColor Yellow
}

# Run tests
Write-Host 'Running tests (pytest)...'
$pythonExeWin = '.venv\Scripts\python.exe'
$pythonExeUnix = '.venv\bin\python.exe'
if (Test-Path $pythonExeWin) {
    & $pythonExeWin -m pytest -q
} elseif (Test-Path $pythonExeUnix) {
    & $pythonExeUnix -m pytest -q
} else {
    & python -m pytest -q
}
if ($LASTEXITCODE -ne 0) { Abort 'Tests failed. Fix failing tests before releasing.' }
Write-Host 'Tests passed.' -ForegroundColor Green

# Quick scan for Google API key pattern
Write-Host "Scanning repository for potential API keys (pattern 'AIzaSy')..."
$secrets = Select-String -Path * -Pattern 'AIzaSy' -SimpleMatch -Recurse -ErrorAction SilentlyContinue
if ($secrets) {
    Write-Host 'Potential key-like strings found:' -ForegroundColor Yellow
    $secrets | ForEach-Object { Write-Host "  $($_.Path): $($_.Line.Trim())" -ForegroundColor Yellow }
    if ($AutoYes.IsPresent) { $ans = 'N' } else { $ans = Read-Host 'Found potential keys. Abort release? (Y/N)' }
    if ($ans -match '^[Yy]') { Abort 'Aborted due to detected key-like strings.' }
}

# Confirm proceeding
if ($AutoYes.IsPresent) { $proceed = 'Y' } else { $proceed = Read-Host "Proceed to commit, tag v1.0.0, push branch '$Branch' and create release? (Y/N)" }
if ($proceed -notmatch '^[Yy]') { Abort 'Aborted by user.' }

# Ensure on branch
git checkout $Branch
if ($LASTEXITCODE -ne 0) { Abort "Failed to checkout branch $Branch" }

git pull origin $Branch
if ($LASTEXITCODE -ne 0) { Write-Host 'Warning: git pull failed or branch not found remotely' -ForegroundColor Yellow }

# Commit any staged changes
$porcelain = git status --porcelain
if ($porcelain) {
    Write-Host 'Staging and committing changes...'
    git add -A
    git commit -m "chore(release): v1.0.0 - initial course submission"
    if ($LASTEXITCODE -ne 0) { Abort 'Git commit failed.' }
} else {
    Write-Host 'No changes to commit.'
}

# Push branch
Write-Host "Pushing branch $Branch..."
git push origin $Branch
if ($LASTEXITCODE -ne 0) { Abort 'Failed to push branch.' }

# Create annotated tag
Write-Host 'Creating annotated tag v1.0.0...'
# If tag exists locally, skip creating
$tagExists = (git tag --list v1.0.0) -ne ''
if ($tagExists) {
    Write-Host 'Tag v1.0.0 already exists. Skipping tag creation.' -ForegroundColor Yellow
} else {
    git tag -a v1.0.0 -m "Release v1.0.0"
    if ($LASTEXITCODE -ne 0) { Abort 'Failed to create tag.' }
}

# Push tag
Write-Host 'Pushing tag v1.0.0 to origin...'
git push origin v1.0.0
if ($LASTEXITCODE -ne 0) { Write-Host 'Warning: pushing tag may have failed or tag already exists remotely' -ForegroundColor Yellow }

# Prepare gh release command
$draftFlag = ''
if ($Draft.IsPresent) { $draftFlag = '--draft' }
$ghCmd = "gh release create v1.0.0 report.pdf --title ""v1.0.0 - Band Name Generator"" --notes-file RELEASE_NOTES.md --target $Branch $draftFlag"

if (Get-Command gh -ErrorAction SilentlyContinue) {
    Write-Host "About to run: $ghCmd"
    if ($AutoYes.IsPresent) { $runRel = 'Y' } else { $runRel = Read-Host 'Run GitHub release now? (Y/N)' }
    if ($runRel -match '^[Yy]') {
        iex $ghCmd
        if ($LASTEXITCODE -ne 0) { Write-Host 'gh release command returned error. Check gh auth and parameters.' -ForegroundColor Yellow }
    } else {
        Write-Host 'Skipped GitHub release creation. You can run the command manually when ready.'
        Write-Host "Command: $ghCmd"
    }
} else {
    Write-Host 'gh CLI not found. Install from https://cli.github.com/ or create the release using the GitHub web UI.' -ForegroundColor Yellow
    Write-Host "Suggested command: $ghCmd"
}

Write-Host 'Release helper finished.' -ForegroundColor Green
