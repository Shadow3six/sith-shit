#!/usr/bin/env pwsh
param(
    [Parameter(Position=0)]
    [ValidateSet('server','seed','reset')]
    [string]$command
)
$ErrorActionPreference='SilentlyContinue'
$script = Join-Path $PSScriptRoot server.py
$python = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $python) { $python = 'C:\Users\Austi\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe' }
switch ($command) {
    'server' { & $python $script; break }
    'seed' {
        $seed = Join-Path $PSScriptRoot seed-from-arbitrage.py
        if (Test-Path $seed) { & $python $seed }
        else { Write-Host 'seed script not found'; exit 1 }
    }
    'reset' {
        if (Test-Path (Join-Path $PSScriptRoot data\store.sqlite3)) { Remove-Item (Join-Path $PSScriptRoot data\store.sqlite3) -Force }
        Write-Host 'store reset'
    }
    default { Write-Host "usage: store-cli.ps1 <server|seed|reset>" }
}
