#!/usr/bin/env bash
# RAM-Dateien für Longsleeve-Video 3B (flüssigerer Take, 30 fps; Composition LongsleeveTikTok3B), z. B. nach einem Neustart.
# bash scripts/setup_ls4.sh
set -e
cd "$(dirname "$0")/.."
bash scripts/setup_ls3.sh > /dev/null   # Bilder und Klänge aus Video 3
D=/dev/shm/ls4
mkdir -p $D/src
[ -s $D/src/v.mov ] || curl -sSL --max-time 900 -o $D/src/v.mov "https://drive.usercontent.google.com/download?id=1BxDFDtLlhkwaTHWjNEXW7l8oPICoy3xw&export=download&confirm=t"
[ -s $D/clip.mp4 ] || ffmpeg -v error -y -threads 4 -i $D/src/v.mov -map 0:v:0 -vf "scale=1440:2560:flags=lanczos" -c:v libx264 -preset medium -crf 14 -pix_fmt yuv420p -r 30 -an $D/clip.mp4
mkdir -p public_ls4
ln -sfn ../public/fonts public_ls4/fonts
ln -sfn ../public/brand public_ls4/brand
ln -sfn /dev/shm/ls3 public_ls4/ls3
ln -sfn $D public_ls4/ls4
grep -q public_ls4 .gitignore || echo "public_ls4/" >> .gitignore
echo "LS4 bereit"
