<#
.SYNOPSIS
  Deploy a containerized API to Fly.io using the remote builder.

.DESCRIPTION
  `--remote-only` builds on Fly's builder, so no local Docker engine is needed.
  The Dockerfile + fly.toml at the repo root drive the build. Pair with
  autoscale-to-zero in fly.toml to keep idle cost near zero.

.EXAMPLE
  .\deploy-api-fly.ps1 -App my-api
#>
param(
  [Parameter(Mandatory)][string]$App,
  [string]$Flyctl = "$HOME\.fly\bin\flyctl.exe"
)

$ErrorActionPreference = 'Stop'

if (-not (Test-Path $Flyctl)) { throw "flyctl not found at $Flyctl" }

Write-Host "─── Deploying $App to Fly (remote build) ───" -ForegroundColor Cyan
& $Flyctl deploy --app $App --remote-only
if ($LASTEXITCODE -ne 0) { throw 'fly deploy failed' }

Write-Host "Deployed $App." -ForegroundColor Green
