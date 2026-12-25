#!/bin/bash
set -euo pipefail
mkdir -p AppDir/{opt,usr/share/applications,DEBIAN}
cp -a dist/Miu AppDir/opt/
cp bunny.svg AppDir/miu.svg
cat > AppDir/miu.desktop <<'ENTRY'
[Desktop Entry]
Name=Miu
Exec=Miu
Type=Application
Icon=miu
Categories=Utility;
ENTRY
sed -e 's@Exec=Miu@Exec=/opt/Miu/Miu@' -e 's@Icon=miu@Icon=/opt/Miu/_internal/bunny.svg@' AppDir/miu.desktop > AppDir/usr/share/applications/miu.desktop
cat > AppDir/DEBIAN/control <<'CONTROL'
Package: miu
Version: 0.1.0
Architecture: amd64
Maintainer: Miu contributors
Description: Local-first desktop companion preview
Depends: libegl1, libxkbcommon0, libpulse0, libxcb-cursor0, libopengl0
CONTROL
dpkg-deb --root-owner-group --build AppDir dist/Miu-unsigned.deb
cat > AppDir/AppRun <<'RUN'
#!/bin/sh
exec "$(dirname "$0")/opt/Miu/Miu" "$@"
RUN
chmod +x AppDir/AppRun
if command -v appimagetool; then ARCH=x86_64 appimagetool AppDir dist/Miu-unsigned.AppImage; else echo "AppImage requires a verified appimagetool binary on runner"; fi
