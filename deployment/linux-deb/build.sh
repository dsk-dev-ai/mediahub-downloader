#!/usr/bin/env bash
#
# Build a .deb package for MediaHub Downloader
#
# Usage: ./deployment/linux-deb/build.sh
#
# Prerequisites:
#   - dpkg-deb
#   - PyInstaller (built via build_linux.sh first)
#

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
DEB_DIR="${SCRIPT_DIR}/mediahub-downloader"
BUILD_DIR="${PROJECT_DIR}/dist"

VERSION="2.0.0"
PACKAGE="mediahub-downloader"
ARCH="amd64"

echo "==> Building .deb package for ${PACKAGE} v${VERSION}"

# ---------------------------------------------------------------------------
# Step 1: Build with PyInstaller
# ---------------------------------------------------------------------------
echo "==> Running PyInstaller build..."
if [[ ! -f "${BUILD_DIR}/${PACKAGE}" ]]; then
    "${PROJECT_DIR}/deployment/build/build_linux.sh"
else
    echo "    Binary already exists at ${BUILD_DIR}/${PACKAGE}"
fi

# ---------------------------------------------------------------------------
# Step 2: Prepare DEBIAN directory
# ---------------------------------------------------------------------------
echo "==> Preparing package structure..."
mkdir -p "${DEB_DIR}/DEBIAN"

# control file is already written — verify it exists
if [[ ! -f "${DEB_DIR}/DEBIAN/control" ]]; then
    echo "ERROR: ${DEB_DIR}/DEBIAN/control not found"
    exit 1
fi

# ---------------------------------------------------------------------------
# Step 3: Copy binary
# ---------------------------------------------------------------------------
mkdir -p "${DEB_DIR}/usr/local/bin"
cp "${BUILD_DIR}/${PACKAGE}" "${DEB_DIR}/usr/local/bin/${PACKAGE}"
chmod 755 "${DEB_DIR}/usr/local/bin/${PACKAGE}"

# ---------------------------------------------------------------------------
# Step 4: Create desktop entry
# ---------------------------------------------------------------------------
mkdir -p "${DEB_DIR}/usr/share/applications"
cat > "${DEB_DIR}/usr/share/applications/mediahub-downloader.desktop" << EOF
[Desktop Entry]
Type=Application
Name=MediaHub Downloader
GenericName=Media Downloader
Comment=Free, fast, open-source media downloader
Exec=${PACKAGE}
Icon=mediahub-downloader
Categories=AudioVideo;Network;Utility;
Terminal=false
StartupNotify=true
Keywords=video;audio;downloader;youtube;tiktok;
EOF

# ---------------------------------------------------------------------------
# Step 5: Copy icon
# ---------------------------------------------------------------------------
ICON_SRC="${PROJECT_DIR}/mediahub/ui/assets/icons/app.png"
if [[ -f "${ICON_SRC}" ]]; then
    mkdir -p "${DEB_DIR}/usr/share/icons/hicolor/256x256/apps"
    cp "${ICON_SRC}" "${DEB_DIR}/usr/share/icons/hicolor/256x256/apps/mediahub-downloader.png"
else
    echo "    WARNING: app icon not found at ${ICON_SRC}"
fi

# ---------------------------------------------------------------------------
# Step 6: Build the .deb package
# ---------------------------------------------------------------------------
echo "==> Building .deb..."
DEB_FILE="${BUILD_DIR}/${PACKAGE}_${VERSION}_${ARCH}.deb"
fakeroot dpkg-deb --build "${DEB_DIR}" "${DEB_FILE}"

# ---------------------------------------------------------------------------
# Step 7: Verify
# ---------------------------------------------------------------------------
echo ""
echo "==> Package built successfully!"
dpkg-deb --info "${DEB_FILE}"
echo ""
dpkg-deb --contents "${DEB_FILE}"

# ---------------------------------------------------------------------------
# Cleanup
# ---------------------------------------------------------------------------
echo "==> Cleaning up build directory..."
rm -rf "${DEB_DIR}/usr"

echo ""
echo "==> Done. Package: ${DEB_FILE}"
