$ErrorActionPreference='Stop'
$env:PYINSTALLER_CONFIG_DIR="$pwd/build/cache"
python release/archive.py prepare
if ($LASTEXITCODE) {throw "Archive failed"}
python release/msi.py
if ($LASTEXITCODE) {throw "MSI failed"}
python -m PyInstaller --clean --windowed --onefile --noconfirm --name Miu-0.1.0-Setup-unsigned --add-data "dist/Miu-0.1.0-x64-unsigned.msi:." --log-level WARN release/setup.py
if ($LASTEXITCODE) {throw "Setup failed"}
python release/archive.py

if ($LASTEXITCODE) {throw "Checksums failed"}
python release/check.py
if ($LASTEXITCODE) {throw "Integrity failed"}
