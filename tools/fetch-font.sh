#!/bin/sh
# Re-fetch Halant (the typeface the stylist chose in Acuity) and base64 it for
# embedding. Only needed if Google bumps the font version.
set -e
cd "$(dirname "$0")/.."
curl -s "https://fonts.gstatic.com/s/halant/v17/u-4-0qaujRI2Pbsn2NhnsS5mew.woff2"      -o /tmp/h400.woff2
curl -s "https://fonts.gstatic.com/s/halant/v17/u-490qaujRI2PbsvB_xynAxrUQRBXw.woff2" -o /tmp/h600.woff2
base64 -i /tmp/h400.woff2 | tr -d '\n' > fonts/halant400.b64
base64 -i /tmp/h600.woff2 | tr -d '\n' > fonts/halant600.b64
echo "fonts refreshed; now run: python3 build.py"
