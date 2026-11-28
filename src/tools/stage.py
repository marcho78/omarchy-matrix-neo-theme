# Stages THE CHOICE (src/neo-choice.src.owl, built into omalauncher/) on the phone as zz-stage.owl (a panel no gesture picks: it shows nowhere) for owl-check, with
# a source that takes N s so the preview renders N s in, and optionally fixed sequence moments and a frame log.
#   python3 src/tools/stage.py [--late 6] [--rk 2.5] [--bk 0.6] [--bench] [--code x.agsl]
import argparse, os, subprocess, sys, time
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--late", type=float, default=0)
ap.add_argument("--rk", type=float, default=None, help="show the red sequence this many seconds in")
ap.add_argument("--bk", type=float, default=None)
ap.add_argument("--bench", action="store_true")
ap.add_argument("--words", action="store_true", help="all the words typed out already")
a = ap.parse_args()
subprocess.run([sys.executable, os.path.join(here, "build.py"), "choice"], check=True, capture_output=True)
s = open(os.path.join(here, "..", "omalauncher", "matrix-neo-choice.owl")).read()
tok = str(int(time.time() * 1000))
if a.late:
    s = s.replace("  source sys = android.system every 60s\n", "  source sys = android.system every 60s\n  source late%s = cmd(\"sleep %g; echo %s\") every 1h\n" % (tok, a.late, tok), 1)
LOG = os.path.expanduser("~/.cache/matrix-neo/bench.log")
if a.bench:
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    open(LOG, "w").write("")
    s = s.replace("  state shut = false\n", "  state shut = false\n  state bn = 0\n", 1)
    s = s.replace("    lastT = time\n", "    lastT = time\n    bn = bn + 1\n    if bn % 5 == 0 {\n      run(\"date +%s.%N >> " + LOG + "\")\n    }\n", 1)
# fixed moments: the shader and the words read rk/bk as ages from the stamps; pin the stamps relative to time
if a.rk is not None:
    s = s.replace("  let rk = rkAt >= 0 ? time - rkAt : -1\n", "  let rk = %g\n" % a.rk, 1)
    s = s.replace("uniforms: { ink: accent, hot: hotc, pl: PL, rkAt: rkAt, bkAt: bkAt }", "uniforms: { ink: accent, hot: hotc, pl: PL, rkAt: time - %g, bkAt: -1 }" % a.rk, 1)
if a.bk is not None:
    s = s.replace("  let bk = bkAt >= 0 ? time - bkAt : -1\n", "  let bk = %g\n" % a.bk, 1)
    s = s.replace("uniforms: { ink: accent, hot: hotc, pl: PL, rkAt: rkAt, bkAt: bkAt }", "uniforms: { ink: accent, hot: hotc, pl: PL, rkAt: -1, bkAt: time - %g }" % a.bk, 1)
    s = s.replace("      close()\n", "", 1)
if a.words:
    for k in ("(time - 0.55)", "(time - 1.75)", "(time - 2.9)", "(time - 3.5)"):
        s = s.replace(k, "(%s + 30)" % k[1:-1])
dst = os.path.expanduser("~/.config/omalauncher/widgets/zz-stage.owl")
open(dst + ".tmp", "w").write(s)
os.replace(dst + ".tmp", dst)
time.sleep(2)
r = subprocess.run(["owl-check", dst], capture_output=True, text=True, timeout=180)
print(r.stdout.strip(), r.stderr.strip())
if a.bench:
    time.sleep(1)
    ts = [float(x) for x in open(LOG).read().split()]
    if len(ts) >= 2:
        d = sorted((ts[i + 1] - ts[i]) / 5 for i in range(len(ts) - 1))
        print("%d stamps, frame ms median %.1f, min %.1f, max %.1f" % (len(ts), d[len(d) // 2] * 1000, d[0] * 1000, d[-1] * 1000))
    else:
        print("%d stamps" % len(ts))
