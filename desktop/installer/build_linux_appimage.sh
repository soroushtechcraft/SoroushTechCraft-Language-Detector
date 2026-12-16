#!/usr/bin/env bash
set -euo pipefail
APP_NAME="SoroushTechCraft-Language-Detector"
VERSION="${APP_VERSION:-0.3.0}"
APPDIR="dist/$APP_NAME.AppDir"
mkdir -p "$APPDIR/usr/bin" "$APPDIR/usr/share/applications"
cp "dist/$APP_NAME" "$APPDIR/usr/bin/$APP_NAME"
cat > "$APPDIR/$APP_NAME.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=SoroushTechCraft Language Detector
Exec=$APP_NAME
Icon=utilities-terminal
Categories=Utility;Education;
Terminal=false
EOF
cp "$APPDIR/$APP_NAME.desktop" "$APPDIR/usr/share/applications/"
ln -sf "$APP_NAME.desktop" "$APPDIR/$APP_NAME.desktop"
cat > "$APPDIR/AppRun" <<EOF
#!/usr/bin/env bash
HERE="$(dirname "$(readlink -f "$0")")"
exec "$HERE/usr/bin/$APP_NAME" "$@"
EOF
chmod +x "$APPDIR/AppRun"
if [ -n "${APPIMAGE_TOOL:-}" ]; then
  APPIMAGE_EXTRACT_AND_RUN=1 "$APPIMAGE_TOOL" --no-appstream "$APPDIR" "dist/$APP_NAME-Linux-$VERSION.AppImage"
else
  echo "Set APPIMAGE_TOOL to a pinned appimagetool binary." >&2
  exit 2
fi
