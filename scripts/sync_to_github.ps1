param(
    [switch]$PullFromServer,
    [string]$Message = "",
    [string]$Remote = "origin",
    [string]$Branch = "main"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Push-Location $RepoRoot

try {
    if ($PullFromServer) {
        Write-Host "[1/3] Pulling latest lightweight research reports from server..." -ForegroundColor Cyan
        python "$PSScriptRoot\sync_from_server.py"
    }

    Write-Host "[2/3] Staging and committing documentation updates..." -ForegroundColor Cyan
    git add -A
    $status = git status --porcelain
    if (-not $status) {
        Write-Host "No changes to commit." -ForegroundColor Yellow
    } else {
        if (-not $Message) {
            $ts = Get-Date -Format "yyyy-MM-dd HH:mm"
            $Message = "docs: sync PAM research progress ($ts)"
        }
        git commit -m $Message
    }

    $remotes = git remote
    if ($remotes -notcontains $Remote) {
        Write-Host "[!] Remote '$Remote' is not configured yet." -ForegroundColor Yellow
        Write-Host "    Create a PRIVATE empty repo on GitHub (https://github.com/new), then run:" -ForegroundColor Yellow
        Write-Host "    git remote add origin git@github.com:TIANWENtianw/<your-private-repo>.git" -ForegroundColor White
        Write-Host "    git push -u origin $Branch" -ForegroundColor White
        exit 0
    }

    Write-Host "[3/3] Pushing to private GitHub repository ($Remote/$Branch) via SSH..." -ForegroundColor Cyan
    git push -u $Remote $Branch
    Write-Host "Sync to GitHub succeeded!" -ForegroundColor Green
}
finally {
    Pop-Location
}
