import numpy as np
from PIL import Image

A = "/mnt/c/Users/Administrator/gt23553/renders_ab/"
B = "/mnt/c/Users/Administrator/gt23553/renders_ab2/"


def load(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.float32) / 255.0


def skin_stats(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (r > 0.55) & (r > g * 1.02) & (g > b * 1.02) & (r < 0.98)
    return m.mean(), (a[m].mean(0) * 255).round(1), (a[m][:, 0].mean() - a[m][:, 2].mean()) * 255


for tag in ("05_head_closeup.png", "01_front.png", "02_three_quarter.png"):
    a1, a2 = load(A + tag), load(B + tag)
    f1, m1, rb1 = skin_stats(a1)
    f2, m2, rb2 = skin_stats(a2)
    print(tag, "skin_frac %.3f->%.3f" % (f1, f2), "rgb", m1, "->", m2, "R-B %.1f -> %.1f" % (rb1, rb2))

# iris: brown-ish pixels inside eye closeup
for p in ("eye_closeup_v2.png", "eye_closeup_v3.png"):
    a = load(B + p)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (r > b * 1.15) & (r < 0.75) & (r > 0.06)
    print(p, "iris_px", int(m.sum()), "mean_rgb", (a[m].mean(0) * 255).round(1), "Vmean %.3f" % a[m].max(1).mean())

# hair fibre edges: gradient count in hair area of head closeup
for tag in ("05_head_closeup.png",):
    for base, nm in ((A, "v2"), (B, "v3")):
        a = load(base + tag)
        dark = a.max(2) < 0.30
        g = np.abs(np.diff(a.mean(2), axis=1, append=0))
        thr = g > 0.06
        print(nm, tag, "hair_dark_frac %.3f" % dark.mean(), "edge_density_on_dark %.4f" % (thr & dark).sum() / max(dark.sum(), 1),
              "edge_density_all %.4f" % thr.mean())
