#!/usr/bin/env pwsh
Write-Host "Building handbook index..."
& uv run build_index.py
Write-Host "Exit code: $LASTEXITCODE"
