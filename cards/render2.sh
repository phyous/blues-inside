#!/bin/zsh
# render2.sh name... : s-NAME.html -> s-NAME.jpg (2400x1260). "product" shoots the live player instead.
BIN=$(ls -d ~/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-mac-arm64/chrome-headless-shell | tail -1)
cd ${0:A:h}
for n in "$@"; do
  if [ "$n" = product ]; then url="file://${0:A:h:h}/deploy/public/index.html?shot=1&t=${T:-17.2}#${SLUG:-elise-goes-south}"; else url="file://$PWD/s-$n.html"; fi
  "$BIN" --headless --hide-scrollbars --force-device-scale-factor=2 --window-size=1200,630 --virtual-time-budget=9000 --allow-file-access-from-files \
    --screenshot=$PWD/s-$n.png "$url" >/dev/null 2>&1
  sips -s format jpeg -s formatOptions 90 s-$n.png --out s-$n.jpg >/dev/null 2>&1
  echo "$n: $(sips -g pixelWidth -g pixelHeight s-$n.png | tail -2 | awk '{print $2}' | tr '\n' 'x' | sed 's/x$//'), $(( $(stat -f%z s-$n.jpg) / 1024 )) KB"
done
