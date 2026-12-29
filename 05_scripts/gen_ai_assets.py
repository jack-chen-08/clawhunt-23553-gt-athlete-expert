import json, os, re, base64, hashlib, time, urllib.request
from PIL import Image

ROOT = os.path.expanduser("~/work/gt/won/23553/assets_ai")
RAW = os.path.join(ROOT, "raw")
os.makedirs(RAW, exist_ok=True)

env = {}
for l in open(os.path.expanduser("~/.hermes/.env"), errors="replace"):
    l = l.strip()
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")

JOBS = [
    ("skin_tone", "jpg", (
        "extreme macro photograph of a human skin surface filling the entire frame, no face, no facial "
        "features, no eyes, no lips, no hair, uniform field, flat even diffuse lighting, no shadow, "
        "no specular highlight, light-medium asian skin tone with soft rosy pink redness blotches "
        "and warm peachy gradient variation, seamless tileable texture map, very smooth, high detail"
    )),
    ("iris", "jpg", (
        "macro photograph of one human iris, brown hazel eye, very high detail radial fibers and crypts, "
        "dark limbal ring at outer edge, pure black pupil at center, iris circle centered and filling "
        "the full square frame edge to edge, pure solid black background, sharp focus, texture map, "
        "no eyelashes, no eyelids, no sclera, no skin"
    )),
    ("hair_alpha", "png", (
        "pure black background, hundreds of fine pure white vertical hair strands alpha mask, thin "
        "wispy strands tapering to sharp tips, evenly distributed top to bottom, seamless tileable "
        "pattern, high contrast pure black and pure white, high frequency detail, flat greyscale map"
    )),
]

meta = []
for name, ext, prompt in JOBS:
    body = {
        "model": env["ARK_IMAGE_MODEL"],
        "prompt": prompt,
        "size": "1024x1024",
        "response_format": "b64_json",
        "n": 1,
        "watermark": False,
    }
    req = urllib.request.Request(
        env["ARK_BASE_URL"] + "/images/generations",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + env["ARK_API_KEY"]},
    )
    ok = False
    for attempt in range(3):
        try:
            r = json.loads(urllib.request.urlopen(req, timeout=240).read())
            d = r["data"][0]
            raw = os.path.join(RAW, name + ".raw.png")
            if "b64_json" in d:
                open(raw, "wb").write(base64.b64decode(d["b64_json"]))
            else:
                urllib.request.urlretrieve(d["url"], raw)
            ok = True
            break
        except Exception as e:
            print("retry", name, attempt, repr(e)[:200], flush=True)
            time.sleep(5)
    if not ok:
        meta.append({"name": name, "error": True})
        continue
    out = os.path.join(ROOT, name + "." + ext)
    im = Image.open(raw)
    if ext == "jpg":
        im.convert("RGB").save(out, "JPEG", quality=96, subsampling=0)
    else:
        im.convert("RGBA").save(out, "PNG")
    h = hashlib.sha256(open(out, "rb").read()).hexdigest()
    hraw = hashlib.sha256(open(raw, "rb").read()).hexdigest()
    meta.append({
        "name": name, "file": out, "bytes": os.path.getsize(out), "sha256": h,
        "raw_file": raw, "raw_sha256": hraw,
        "size": list(Image.open(out).size), "mode": Image.open(out).mode,
        "model": env["ARK_IMAGE_MODEL"], "prompt": prompt, "watermark": False,
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
    })
    print("OK", name, out, os.path.getsize(out), h[:16], flush=True)

json.dump(meta, open(os.path.join(ROOT, "ai_assets_meta.json"), "w"),
          ensure_ascii=False, indent=2)
print("DONE", len(meta), flush=True)
