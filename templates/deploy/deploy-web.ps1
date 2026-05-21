<#
.SYNOPSIS
  Build a static site + a sub-app SPA, merge them, and deploy to Cloudflare Pages.

.DESCRIPTION
  Generic version of a "marketing site at the root + SPA under a subpath" deploy.
  Builds two npm projects, copies the SPA's build into <site>/dist/<subpath>, then
  runs `wrangler pages deploy` on the merged tree. Ship a `_redirects` file in the
  site's public/ to rewrite SPA routes to the SPA index.

.EXAMPLE
  .\deploy-web.ps1 -ProjectName my-web
#>
param(
  [string]$RepoRoot = (Get-Location).Path,
  [string]$SiteDir = 'landing',
  [string]$AppDir = 'consumer-app',
  [string]$AppSubpath = 'app',
  [Parameter(Mandatory)][string]$ProjectName,
  [string]$Branch = 'production'
)

$ErrorActionPreference = 'Stop'

function Build-Project([string]$Dir) {
  Write-Host "─── Building $Dir ───" -ForegroundColor Cyan
  Push-Location (Join-Path $RepoRoot $Dir)
  try {
    npm run build
    if ($LASTEXITCODE -ne 0) { throw "build failed: $Dir" }
  } finally { Pop-Location }
}

Build-Project $SiteDir
Build-Project $AppDir

Write-Host "─── Merging $AppDir/dist into $SiteDir/dist/$AppSubpath ───" -ForegroundColor Cyan
$Dest = Join-Path $RepoRoot (Join-Path "$SiteDir\dist" $AppSubpath)
if (Test-Path $Dest) { Remove-Item -Recurse -Force $Dest }
Copy-Item -Recurse (Join-Path $RepoRoot "$AppDir\dist") $Dest

Write-Host "─── Deploying to Cloudflare Pages ($ProjectName) ───" -ForegroundColor Cyan
Push-Location (Join-Path $RepoRoot $SiteDir)
try {
  npx wrangler pages deploy dist --project-name $ProjectName --branch $Branch --commit-dirty=true
  if ($LASTEXITCODE -ne 0) { throw 'wrangler deploy failed' }
} finally { Pop-Location }

Write-Host 'Done.' -ForegroundColor Green
