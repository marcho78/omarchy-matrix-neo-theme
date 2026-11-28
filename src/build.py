#!/usr/bin/env python3
"""Builds Matrix Neo's launcher files from these sources into ../omalauncher/ (the repo's ready-to-use folder).

  python3 build.py                       writes ../omalauncher/*.owl (all of them)
  python3 build.py --install [names...]  and copies them into ~/.config/omalauncher/widgets
                                         names: face, drawer, choice (default: all); a file that's already
                                         the same as the installed one isn't written again (no reload)
  python3 build.py --stage choice        installs it as zz-stage.owl instead, for owl-check (a panel no gesture
                                         picks shows nowhere); delete it and its .check/.preview/.errors after

Each .src.owl gets {SHADER} (glyphs.agsl + its own .agsl), {HUDFONT} (Share Tech Mono cut to Latin, base64) and
{SND_name} (sounds/name.ogg or .wav, base64).
"""
import base64, os, re, shutil, sys
here = os.path.dirname(os.path.abspath(__file__))
W = os.path.expanduser("~/.config/omalauncher/widgets")
OUT = os.path.normpath(os.path.join(here, "..", "omalauncher"))
font = base64.b64encode(open(os.path.join(here, "fonts/hud-subset.ttf"), "rb").read()).decode()
glyphs = open(os.path.join(here, "glyphs.agsl")).read()
TARGETS = {
    "face": ("neo-face.src.owl", "face.agsl", "matrix-neo.owl"),
    "drawer": ("neo-drawer.src.owl", "drawer.agsl", "matrix-neo-drawer.owl"),
    "choice": ("neo-choice.src.owl", "choice.agsl", "matrix-neo-choice.owl"),
}


def sound(name):
    for ext in (".ogg", ".wav"):
        p = os.path.join(here, "sounds", name + ext)
        if os.path.exists(p):
            return base64.b64encode(open(p, "rb").read()).decode()
    sys.exit("no sound for {SND_%s}" % name)


def build(src, shader, out):
    s = open(os.path.join(here, src)).read()
    code = glyphs + open(os.path.join(here, shader)).read()
    assert '"""' not in code
    s = s.replace("{SHADER}", "\n" + code).replace("{HUDFONT}", font)
    s = re.sub(r"\{SND_(\w+)\}", lambda m: sound(m.group(1)), s)
    assert "{SHADER}" not in s and "{HUDFONT}" not in s
    p = os.path.join(OUT, out)
    open(p, "w").write(s)
    print("wrote", p, len(s) // 1024, "KB")
    return p


def install(p, name=None):
    dst = os.path.join(W, name or os.path.basename(p))
    new = open(p).read()
    if os.path.exists(dst) and open(dst).read() == new:
        print("unchanged", dst)
        return
    shutil.copy(p, dst + ".new")
    os.replace(dst + ".new", dst)
    print("installed", dst)


args = [a for a in sys.argv[1:] if not a.startswith("--")]
names = args or list(TARGETS)
outs = [build(*TARGETS[n]) for n in names]
if "--stage" in sys.argv:
    assert len(outs) == 1
    install(outs[0], "zz-stage.owl")
elif "--install" in sys.argv:
    for p in outs:
        install(p)
