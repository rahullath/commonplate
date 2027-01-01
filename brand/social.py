"""Renders the social banners with headless Firefox, in the brand fonts.

    python brand/build.py && python brand/social.py      (needs Firefox and a network for Google Fonts)
"""
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

BRAND = Path(__file__).resolve().parent
OUT = BRAND / "social"
FONTS = ("https://fonts.googleapis.com/css2?family=Anybody:wdth,wght@50..150,100..900"
         "&family=Archivo:wght@500;600;800&family=Caveat:wght@700&display=block")

# the lockup's viewBox, to size it without letting the browser letterbox it
_LOCKUP_W, _LOCKUP_H = (float(v) for v in
                        re.search(r'viewBox="\S+ \S+ (\S+) (\S+)"', (BRAND / "logo" / "lockup.svg").read_text()).groups())

# name: (width, height, headline size, logo width, show the feature line)
SIZES = {
    "og-1200x630": (1200, 630, 150, 360, True),
    "x-header-1500x500": (1500, 500, 112, 320, False),
    "linkedin-1584x396": (1584, 396, 92, 300, False),
    "square-1080x1080": (1080, 1080, 250, 460, True),
    "producthunt-1270x760": (1270, 760, 180, 400, True),
    "github-social-1280x640": (1280, 640, 152, 370, True),
}


def page(w, h, head, logo, features):
    lockup = (BRAND / "logo" / "lockup.svg").read_text(encoding="utf-8").replace("<svg ", f'<svg width="{logo}" height="{round(logo * _LOCKUP_H / _LOCKUP_W)}" ', 1)
    wide = w / h >= 3
    title = ('<span>Cook it.</span> <span class="r">Ride it.</span> <span class="b">Own it.</span>' if wide else
             '<div>Cook it.</div><div class="r">Ride it.</div><div class="b">Own it.</div>')
    line = "Open-source direct ordering for small kitchens. No commission, no middleman."
    big = ""
    if not wide and w / h > 1.3:
        size = round(h * .52)
        big = (BRAND / "logo" / "mark.svg").read_text(encoding="utf-8").replace(
            "<svg ", f'<svg class="big" width="{size}" height="{size}" ', 1)
    return f"""<!doctype html><meta charset="utf-8"><link href="{FONTS}" rel="stylesheet">
<style>
html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:#EFE6D2;color:#17120D;font-family:Archivo,sans-serif}}
.box{{position:relative;box-sizing:border-box;width:{w}px;height:{h}px;padding:{round(h * .08)}px {round(w * .06)}px;
display:flex;flex-direction:column;justify-content:{'center' if wide else 'space-between'};align-items:{'center' if wide else 'flex-start'};gap:{round(h * .06)}px}}
h1{{margin:0;font:900 {head}px/.86 Anybody,sans-serif;font-variation-settings:'wdth' 62;text-transform:uppercase;white-space:nowrap}}
.r{{color:#C8321E}}.b{{color:#1F3FA8}}
p{{margin:0;font-weight:600;font-size:{max(22, round(min(w, h) * .034))}px;line-height:1.35;max-width:{round(w * .86)}px}}
.big{{position:absolute;right:{round(w * .06)}px;top:50%;transform:translateY(-55%)}}
svg{{flex:none}}
.bar{{position:absolute;left:0;right:0;bottom:0;height:{max(10, round(h * .025))}px;background:linear-gradient(90deg,#C8321E 0 33.33%,#1F3FA8 0 66.66%,#F0B21B 0)}}
</style>
<div class="box">{lockup}<h1>{title}</h1>{f'<p>{line}</p>' if features or wide else ''}{big}<div class="bar"></div></div>"""


def main():
    firefox = shutil.which("firefox")
    if not firefox:
        raise SystemExit("Firefox not found")
    OUT.mkdir(exist_ok=True)
    # a snap-packaged Firefox can only read and write under the home directory
    with tempfile.TemporaryDirectory(dir=BRAND) as tmp:
        for name, (w, h, head, logo, features) in SIZES.items():
            src = Path(tmp) / f"{name}.html"
            src.write_text(page(w, h, head, logo, features), encoding="utf-8")
            profile = Path(tmp) / f"profile-{name}"
            profile.mkdir()
            subprocess.run([firefox, "--headless", "--no-remote", "--profile", str(profile),
                            f"--window-size={w},{h}", "--screenshot", str(OUT / f"{name}.png"), src.as_uri()],
                           check=True, timeout=90, capture_output=True)
            print(name)


if __name__ == "__main__":
    main()
