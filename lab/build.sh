#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${STDX:?Set STDX to the absolute path of dynamic/stdx}"
export LD_LIBRARY_PATH="$STDX:${LD_LIBRARY_PATH:-}"
cjc -v
cjc -p src --import-path "$STDX" -L "$STDX" -lstdx.net.http -lstdx.encoding.url -lstdx.net.tls -lstdx.log -lstdx.crypto.x509 -lstdx.crypto.keys -lstdx.crypto.crypto -lstdx.encoding.base64 -lstdx.crypto.digest -lstdx.encoding.hex -o theatre
