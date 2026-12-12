#!/usr/bin/env bash
# Render the 60s Antarctica cold-open test: Remotion -> JPEG frames -> ffmpeg,
# muxed with the narration. Frames-then-ffmpeg because Remotion's bundled ffmpeg
# crashes on this PC (exit 3236495362) -- same workaround as tools/hf_inserts.py.
set -euo pipefail

PROJ="D:/Claude Project/Remotion/zoomout-fx"
OUT="C:/Users/Radhika/Mana_Vizhippunarvu/output/new-explainer-channel/ep01-antarctica/open_test"
FFMPEG="$LOCALAPPDATA/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.0.2-full_build/bin/ffmpeg.exe"
NODE="$HOME/tools/node-v24.19.0-win-x64/node.exe"
CHROME=$(ls "$HOME"/.cache/hyperframes/chrome/chrome-headless-shell/*/chrome-headless-shell-win64/chrome-headless-shell.exe | head -1)
SEQ="$TEMP/zoomout_ep01_seq"

rm -rf "$SEQ"; mkdir -p "$SEQ"

echo "[1/3] rendering frames with Remotion ..."
cd "$PROJ"
"$NODE" node_modules/@remotion/cli/remotion-cli.js render \
  src/index.ts Ep01Open "$SEQ" \
  --sequence --image-format=jpeg --jpeg-quality=94 \
  --props="$OUT/beats.json" \
  --concurrency=4 --log=info \
  --browser-executable="$CHROME"

N=$(ls "$SEQ"/*.jpeg | wc -l)
echo "[2/3] $N frames rendered; encoding ..."

DIGITS=$(ls "$SEQ"/*.jpeg | head -1 | sed 's/.*element-//; s/\.jpeg//' | awk '{print length($0)}')
"$FFMPEG" -y -v error \
  -framerate 30 -i "$SEQ/element-%0${DIGITS}d.jpeg" \
  -i "$OUT/narration.mp3" \
  -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 192k -shortest \
  "$OUT/ep01_open_test.mp4"

echo "[3/3] done:"
ls -la "$OUT/ep01_open_test.mp4"
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$OUT/ep01_open_test.mp4"
rm -rf "$SEQ"
