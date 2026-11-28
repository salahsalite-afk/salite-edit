#!/usr/bin/env bash
# RAM-Dateien für Trackie-Video 2 (src/bf/TrackieTikTok2.tsx, Garage, Longsleeve for free), z. B. nach einem Neustart.
# bash scripts/setup_tr2.sh
set -e
cd "$(dirname "$0")/.."
U=/root/.claude/uploads/a17b8c1e-3970-57a6-9962-bdd85193fd8a
D=/dev/shm/rv
mkdir -p $D/src $D/img $D/snd /dev/shm/rtmp /dev/shm/prev
[ -s $D/src/v.mov ] || curl -sSL --max-time 900 -o $D/src/v.mov "https://drive.usercontent.google.com/download?id=1BRzu_xdfyaI_QRBBFpRX1FQoW_Gn8HaZ&export=download&confirm=t"
[ -s $D/src/glitzer.png ] || curl -sSL --max-time 300 -o $D/src/glitzer.png "https://drive.usercontent.google.com/download?id=1xonTmCl3llHDd0t86zRD3AVPAZ49Cs20&export=download&confirm=t"
# Quelle 4K hochkant, 59,94 fps; Proxy 1440x2560 für Zoomsprünge ohne Hochskalieren
[ -s $D/clip.mp4 ] || ffmpeg -v error -y -threads 4 -i $D/src/v.mov -map 0:v:0 -vf "scale=1440:2560:flags=lanczos" -c:v libx264 -preset medium -crf 14 -pix_fmt yuv420p -r 60 -an $D/clip.mp4
.venv/bin/python - <<'PY'
from PIL import Image
U = "/root/.claude/uploads/a17b8c1e-3970-57a6-9962-bdd85193fd8a"
D = "/dev/shm/rv"
def rgb(p):
    im = Image.open(p)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA"); bg = Image.new("RGB", im.size, (255, 255, 255)); bg.paste(im, mask=im.split()[-1]); return bg
    return im.convert("RGB")
for name, p in (("puff", f"{U}/c54269a9-image.jpg"), ("glitzer", f"{D}/src/glitzer.png"), ("poster", f"{U}/d5352b9d-image.png"), ("ls_flat", f"{U}/48a463ce-image.jpg")):
    im = rgb(p)
    if im.width > 1100:
        im = im.resize((1100, round(1100 * im.height / im.width)), Image.LANCZOS)
    im.save(f"{D}/img/{name}.jpg", quality=94)
print("Bilder ok")
PY
.venv/bin/python scripts/coin_sfx.py $D/snd > /dev/null
.venv/bin/python scripts/cut_sfx.py $D/snd > /dev/null
.venv/bin/python scripts/main_sfx.py $D/snd > /dev/null
.venv/bin/python scripts/models_sfx.py $D/snd > /dev/null
cp sfx/whoosh_soft.wav sfx/click.wav sfx/hit_low.wav $D/snd/
mkdir -p public_rv
ln -sfn ../public/fonts public_rv/fonts
ln -sfn ../public/brand public_rv/brand
ln -sfn $D public_rv/rv
grep -q public_rv .gitignore || echo "public_rv/" >> .gitignore
echo "TR2 bereit"
