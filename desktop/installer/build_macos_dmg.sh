#!/usr/bin/env bash
set -euo pipefail
APP_NAME="SoroushTechCraft-Language-Detector"
VERSION="${APP_VERSION:-0.4.0}"
mkdir -p dist/dmg
hdiutil create -volname "$APP_NAME" -srcfolder "dist/$APP_NAME.app" -ov -format UDZO "dist/dmg/$APP_NAME-macOS-$VERSION.dmg"
