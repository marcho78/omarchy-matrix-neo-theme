# Renders an AGSL shader with Skia's CPU backend as omalauncher's ShaderNode does: the header declares size and
# time; uniforms come from JSON (numbers, lists, "#rrggbb[aa]" colours); --img name=file.png binds a
# `uniform shader name;` sampled from 0 to 1 across the image, repeating, as the launcher's Textures(unit = true).
#   python shade.py code.agsl out.png --w 1440 --h 3120 --t 3.5 --u '{"gr": 150}' --img land=land.png
import sys, json, argparse, re, struct
import skia

HEADER = "uniform float2 size;\nuniform float time;\n"
ap = argparse.ArgumentParser()
ap.add_argument("code")
ap.add_argument("out")
ap.add_argument("--w", type=int, default=1440)
ap.add_argument("--h", type=int, default=3120)
ap.add_argument("--t", type=float, default=0.0)
ap.add_argument("--u", default="{}")
ap.add_argument("--img", action="append", default=[])
ap.add_argument("--under", default=None)
a = ap.parse_args()
code = open(a.code).read()
eff, err = None, None
try:
    eff = skia.RuntimeEffect.MakeForShader(HEADER + code)
except Exception as e:
    err = e
if eff is None:
    sys.exit(f"compile failed: {err}")
b = skia.RuntimeShaderBuilder(eff)


def col(s):
    s = s.lstrip("#")
    if len(s) == 6:
        s += "ff"
    return [int(s[i:i + 2], 16) / 255 for i in (0, 2, 4, 6)]


uvals = json.loads(a.u)
arrays = dict((m.group(2), int(m.group(3))) for m in re.finditer(r"uniform\s+(\w+)\s+(\w+)\s*\[(\d+)\]", HEADER + code))
if arrays:
    # skia-python can't set array uniforms: pack the buffer by hand, tightly, in declaration order (images unsupported).
    per = {"kFloat": 1, "kFloat2": 2, "kFloat3": 3, "kFloat4": 4, "kFloat2x2": 4, "kFloat3x3": 9, "kFloat4x4": 16,
           "kInt": 1, "kInt2": 2, "kInt3": 3, "kInt4": 4}
    flat = []
    for u in eff.uniforms():
        n = per[str(u.type).split(".")[-1]] * arrays.get(u.name, 1)
        if u.name == "size":
            v = [float(a.w), float(a.h)]
        elif u.name == "time":
            v = [float(a.t)]
        else:
            v = uvals.get(u.name, [0.0] * n)
            if isinstance(v, str):
                v = col(v)
            elif isinstance(v, (int, float)):
                v = [float(v)]
            else:
                out = []
                for x in v:
                    out.extend(x if isinstance(x, list) else [x])
                v = [float(x) for x in out]
        flat.extend((list(v) + [0.0] * n)[:n])
    shader = eff.makeShader(skia.Data.MakeWithCopy(struct.pack("<%df" % len(flat), *flat)))
else:
    b.setUniform("size", [float(a.w), float(a.h)])
    b.setUniform("time", float(a.t))
    for k, v in uvals.items():
        if isinstance(v, str):
            v = col(v)
        elif isinstance(v, (int, float)):
            v = float(v)
        else:
            flat = []
            for x in v:
                flat.extend(x if isinstance(x, list) else [x])
            v = [float(x) for x in flat]
        b.setUniform(k, v)
    for spec in a.img:
        name, path = spec.split("=", 1)
        img = skia.Image.open(path)
        m = skia.Matrix.Scale(1 / img.width(), 1 / img.height())
        sh = img.makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, skia.SamplingOptions(skia.FilterMode.kLinear), m)
        b.setChild(name, sh)
    shader = b.makeShader()
surf = skia.Surface(a.w, a.h)
c = surf.getCanvas()
c.clear(skia.Color4f(0, 0, 0, 1))
if a.under:
    c.drawImageRect(skia.Image.open(a.under), skia.Rect(0, 0, a.w, a.h))
c.drawRect(skia.Rect(0, 0, a.w, a.h), skia.Paint(Shader=shader))
surf.makeImageSnapshot().save(a.out, skia.kPNG)
print("wrote", a.out)
