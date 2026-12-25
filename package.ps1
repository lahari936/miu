param([ValidateSet('dist','build/staged')][string]$Destination='dist')
$ErrorActionPreference="Stop"
$env:QT_QPA_PLATFORM='offscreen'
$env:PYINSTALLER_CONFIG_DIR="$pwd/build/cache"
$py=(Get-Command python).Source
$base=python -c "import sys;print(sys.base_prefix)"
$env:Path="$(Split-Path $py);$base;$env:SystemRoot\System32;$env:SystemRoot"
python -m PyInstaller --distpath $Destination --clean --noconfirm --windowed --onedir --name Miu --add-data "bunny.svg:." --add-data "speech.py:." --hidden-import pynput.keyboard._win32 --hidden-import pynput.mouse._win32 --exclude-module PySide6.QtWebEngineCore --exclude-module PySide6.QtWebEngineWidgets --log-level WARN main.py
if ($LASTEXITCODE -ne 0) { throw 'Bundle failed' }
$p=Start-Process -FilePath "$pwd/$Destination/Miu/Miu.exe" -ArgumentList "--smoke" -WindowStyle Hidden -PassThru
if (!$p.WaitForExit(60000)) { $p.Kill(); throw "Smoke test timed out" }
if ($p.ExitCode -ne 0) { throw 'Packaged smoke test failed' }
Write-Output 'Packaged smoke passed'
