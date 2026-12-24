# Construit AtelierDesSaisons.exe (installateur + hub + updater + lanceur) dans dist/
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
python -m PyInstaller --noconfirm --clean --onefile --windowed `
  --name AtelierDesSaisons `
  --icon "assets\icon.ico" `
  --add-data "assets;assets" `
  --collect-all customtkinter `
  --hidden-import PIL._tkinter_finder `
  run.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller a échoué ($LASTEXITCODE)" }
$exe = Join-Path $root 'dist\AtelierDesSaisons.exe'
if (-not (Test-Path -LiteralPath $exe)) { throw "AtelierDesSaisons.exe introuvable" }
$h = (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLower()
"Built: $exe"
"SizeMB: $([math]::Round((Get-Item -LiteralPath $exe).Length / 1MB, 2))"
"SHA256: $h"
Set-Content -LiteralPath (Join-Path $root 'dist\AtelierDesSaisons.exe.sha256') -Value "$h  AtelierDesSaisons.exe" -Encoding ASCII
