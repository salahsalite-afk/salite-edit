#!/usr/bin/env bash
# RAM-Dateien für das LIVE-17:30-Video (src/bf/LiveTikTok.tsx), z. B. nach einem Neustart.
# bash scripts/setup_live.sh
set -e
cd "$(dirname "$0")/.."
U=/root/.claude/uploads/a17b8c1e-3970-57a6-9962-bdd85193fd8a
D=/dev/shm/lv
mkdir -p $D/src $D/img $D/snd /dev/shm/rtmp /dev/shm/prev
[ -s $D/src/v.mov ] || curl -sSL --max-time 900 -o $D/src/v.mov "https://drive.usercontent.google.com/download?id=1sHTib8QR0sVlf5uljEap283d8elFJeyo&export=download&confirm=t"
[ -s $D/clip.mp4 ] || ffmpeg -v error -y -threads 4 -i $D/src/v.mov -map 0:v:0 -vf "scale=1440:2560:flags=lanczos" -c:v libx264 -preset medium -crf 14 -pix_fmt yuv420p -r 60 -an $D/clip.mp4
.venv/bin/python - <<'PY'
from PIL import Image
U = "/root/.claude/uploads/a17b8c1e-3970-57a6-9962-bdd85193fd8a"
for name, f in (("ls_patch", "5203d307-image.jpg"), ("ls_flat", "48a463ce-image.jpg"), ("ls_logo", "e332ebeb-image.jpg")):
    im = Image.open(f"{U}/{f}").convert("RGB")
    im.resize((1100, round(1100 * im.height / im.width)), Image.LANCZOS).save(f"/dev/shm/lv/img/{name}.jpg", quality=94)
print("Bilder ok")
PY
.venv/bin/python scripts/coin_sfx.py $D/snd > /dev/null
.venv/bin/python scripts/cut_sfx.py $D/snd > /dev/null
.venv/bin/python scripts/main_sfx.py $D/snd > /dev/null
.venv/bin/python scripts/models_sfx.py $D/snd > /dev/null
cp sfx/whoosh_soft.wav sfx/click.wav sfx/hit_low.wav $D/snd/
mkdir -p public_lv
ln -sfn ../public/fonts public_lv/fonts
ln -sfn ../public/brand public_lv/brand
ln -sfn $D public_lv/lv
grep -q public_lv .gitignore || echo "public_lv/" >> .gitignore
echo "LIVE bereit"
