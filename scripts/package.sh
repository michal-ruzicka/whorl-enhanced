#!/bin/bash
#
# Package Whorl Enhanced extension as XPI
# Usage: ./scripts/package.sh
#
# Every file under src/ goes into the XPI. The archive is reproducible: files
# are added in a fixed order, with fixed permissions and with the timestamp of
# the last commit (or SOURCE_DATE_EPOCH, when set), so the same commit always
# gives a bit-identical XPI.
#

set -euo pipefail

# Get script directory and project root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
SRC_DIR="$PROJECT_ROOT/src"

# Read version from manifest.json
VERSION=$(grep -o '"version":\s*"[^"]*"' "$SRC_DIR/manifest.json" | cut -d'"' -f4)
XPI_NAME="whorl-enhanced-${VERSION}.xpi"

if [ -z "${SOURCE_DATE_EPOCH:-}" ]; then
  SOURCE_DATE_EPOCH=$(git -C "$PROJECT_ROOT" log -1 --format=%ct)
fi

# Create dist directory
DIST_DIR="$PROJECT_ROOT/dist"
mkdir -p "$DIST_DIR"
rm -f "$DIST_DIR/$XPI_NAME"

# Stage a copy of src/ with normalised metadata
STAGE_DIR="$(mktemp -d)"
trap 'rm -rf "$STAGE_DIR"' EXIT
cp -R "$SRC_DIR/." "$STAGE_DIR/"
find "$STAGE_DIR" -type d -exec chmod 755 {} +
find "$STAGE_DIR" -type f -exec chmod 644 {} +
find "$STAGE_DIR" -exec touch -h -d "@$SOURCE_DATE_EPOCH" {} +

# Create XPI (zip): -X drops extra attributes, -D leaves out directory entries
cd "$STAGE_DIR"
find . -type f | LC_ALL=C sort | TZ=UTC zip -q -X -D "$DIST_DIR/$XPI_NAME" -@

echo ""
echo "Created: $DIST_DIR/$XPI_NAME"
sha256sum "$DIST_DIR/$XPI_NAME"
echo ""

# Show contents
echo "Package contents:"
zip -sf "$DIST_DIR/$XPI_NAME"
