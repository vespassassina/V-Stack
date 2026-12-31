#!/bin/sh
# Screenshot the page at desktop and phone width, light and dark, into docs/map/shots/ (gitignored).
ROOT="${1:-.}"
CHROME=""
for c in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
         "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser" \
         "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge" \
         "/Applications/Chromium.app/Contents/MacOS/Chromium"; do
  [ -x "$c" ] && CHROME="$c" && break
done
[ -n "$CHROME" ] || CHROME="$(command -v chromium || command -v google-chrome || true)"
[ -n "$CHROME" ] || exit 1
PAGE="$(cd "$ROOT/docs/map" && pwd)/index.html"
OUT="$ROOT/docs/map/shots"; mkdir -p "$OUT"
# Headless Chrome will not go below 500 px wide, so the phone shot frames the page at 375 px.
printf '<body style="margin:0"><iframe src="../index.html?theme=light" style="border:0;width:375px;height:16000px"></iframe>' > "$ROOT/docs/map/shots/phone-frame.html"
for spec in "desktop 1280 9000 light" "phone 500 16000 frame" "desktop-dark 1280 9000 dark"; do
  set -- $spec
  URL="file://$PAGE?theme=$4"; [ "$4" = frame ] && URL="file://$(cd "$OUT" && pwd)/phone-frame.html"
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size="$2,$3" \
    --screenshot="$OUT/$1.png" "$URL" >/dev/null 2>&1
done
echo "shots: $OUT"
