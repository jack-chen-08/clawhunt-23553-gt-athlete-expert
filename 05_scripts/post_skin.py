import numpy as np
from PIL import Image, ImageFilter

ROOT = "/home/ubuntuuser/work/gt/won/23553/assets_ai/"
RAW = ROOT + "raw/"

im = Image.open(RAW + "skin_tone.raw.png").convert("RGB")
small = np.asarray(im.filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255.0
big = np.asarray(im.filter(ImageFilter.GaussianBlur(220))).astype(np.float32) / 255.0
target = np.array([0.88, 0.72, 0.675], dtype=np.float32)   # rosy multiplier layer
corr = small / np.maximum(big, 1e-3) * target[None, None, :]
lum = corr.mean(axis=2, keepdims=True)
corr = lum + (corr - lum) * 1.35
# boost local variation around the target mean
mean = corr.mean(axis=(0, 1), keepdims=True)
corr = mean + (corr - mean) * 1.9
corr = np.clip(corr, 0.0, 1.0)
w, h = im.size
rolled = np.roll(corr, (h // 2, w // 2), axis=(0, 1))
mask = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / 140.0, 0, 1)
mx = mask[None, :, None] * mask[:, None, None]
tile = corr * mx + rolled * (1 - mx)
out = Image.fromarray((np.clip(tile, 0, 1) * 255).astype(np.uint8))
out.save(ROOT + "skin_tone.jpg", "JPEG", quality=96, subsampling=0)
s = np.asarray(out).astype(np.float32) / 255.0
print("skin", out.size, "mean", np.round(s.mean((0, 1)), 4),
      "R-B", round(float(s[..., 0].mean() - s[..., 2].mean()), 4),
      "std", np.round(s.reshape(-1, 3).std(0), 4))
