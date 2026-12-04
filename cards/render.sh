#!/bin/zsh
# render.sh N... : cardN.html -> cardN.png (2400x1260) -> card-N.jpg
BIN=$(ls -d ~/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-mac-arm64/chrome-headless-shell | tail -1)
cd ${0:A:h}
for n in "$@"; do
  "$BIN" --headless --hide-scrollbars --force-device-scale-factor=2 --window-size=1200,630 --virtual-time-budget=9000 --allow-file-access-from-files \
    --screenshot=$PWD/card$n.png "file://$PWD/card$n.html" >/dev/null 2>&1
  sips -s format jpeg -s formatOptions 90 card$n.png --out card-$n.jpg >/dev/null 2>&1
  echo "card $n: $(sips -g pixelWidth -g pixelHeight card$n.png | tail -2 | awk '{print $2}' | tr '\n' 'x' | sed 's/x$//') png, jpg $(( $(stat -f%z card-$n.jpg) / 1024 )) KB"
done
