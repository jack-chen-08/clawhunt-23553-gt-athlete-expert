from PIL import Image, ImageDraw, ImageFont
import os, json, hashlib

SRC = "/mnt/c/Users/Administrator/gt23553/renders_ab2"
OUT = "/mnt/e/FromC/Users/Administrator/Desktop/23553_AB2档_6机位.png"
FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

tiles = [
    ("01_front.png", "01 正面 Front"),
    ("02_three_quarter.png", "02 3/4 侧 Three-quarter"),
    ("03_side.png", "03 侧面 Side"),
    ("04_back.png", "04 背面 Back"),
    ("05_head_closeup.png", "05 头部特写 Head close-up（AI 皮肤·虹膜·发丝贴图）"),
    ("06_run_pose.png", "06 跑姿 Run pose"),
]

CW, CH = 700, 933
PAD = 18
HEAD = 128
FOOT = 132
COLS, ROWS = 3, 2
W = COLS * CW + (COLS + 1) * PAD
H = HEAD + ROWS * CH + (ROWS + 1) * PAD + FOOT

BG = (18, 18, 20)
img = Image.new("RGB", (W, H), BG)
dr = ImageDraw.Draw(img)

f_title = ImageFont.truetype(FB, 52)
f_sub = ImageFont.truetype(FR, 26)
f_lab = ImageFont.truetype(FB, 24)
f_foot = ImageFont.truetype(FR, 24)

dr.text((PAD + 6, 26), "23553 · 运动员角色 GT（A+B2 生图贴图层）6 机位联系表", font=f_title, fill=(245, 245, 245))
dr.text((PAD + 8, 92), "Blender 5.0.0 / EEVEE Next / 900×1200（头部特写 900×900）/ 全部贴图 18/18 已 pack（含 3 张 AI 生成贴图）",
        font=f_sub, fill=(160, 165, 175))

for i, (fn, label) in enumerate(tiles):
    p = os.path.join(SRC, fn)
    im = Image.open(p).convert("RGB")
    im.thumbnail((CW, CH), Image.LANCZOS)
    cx = PAD + (i % COLS) * (CW + PAD)
    cy = HEAD + PAD + (i // COLS) * (CH + PAD)
    ox = cx + (CW - im.width) // 2
    oy = cy + (CH - im.height) // 2
    img.paste(im, (ox, oy))
    dr.rectangle([cx, cy, cx + CW - 1, cy + CH - 1], outline=(60, 62, 68), width=1)
    tw = dr.textlength(label, font=f_lab)
    dr.rectangle([ox + 8, oy + 8, ox + 8 + tw + 20, oy + 46], fill=(0, 0, 0))
    dr.text((ox + 18, oy + 13), label, font=f_lab, fill=(255, 255, 255))

S = json.load(open("/mnt/c/Users/Administrator/gt23553/final_stats_v3.json"))
BLEND = "/mnt/c/Users/Administrator/gt23553/23553_athlete_expert_tex_v3.blend"
sha = hashlib.sha256(open(BLEND, "rb").read()).hexdigest()
foot = ("实测：%d 对象 / %d 网格 / %s 顶点 / %s 面 / %d 骨 / %d 材质 / %d 贴图全部 packed (%d/%d)  |  "
        "皮肤 = SSS + AI 血色层(Multiply 0.30) · 眼球 = AI 虹膜合成图集 1024² · 头发 = AI 发丝 alpha 细节层" % (
            len(S["objects"]), S["meshes"], format(S["verts_total"], ","), format(S["polys_total"], ","),
            S["bones"], len(S["materials"]), S["img_file_total"], S["img_packed"], S["img_file_total"]))
foot2 = ("工程：C:\\\\Users\\\\Administrator\\\\gt23553\\\\23553_athlete_expert_tex_v3.blend  |  sha256 %s…%s  |  "
         "3 张 AI 贴图 = ARK doubao-seedream-5-0-flash 生成，无第三方许可，我方自有" % (sha[:8], sha[-4:]))
fy = H - FOOT + 22
dr.text((PAD + 6, fy), foot, font=f_foot, fill=(205, 208, 214))
dr.text((PAD + 6, fy + 40), foot2, font=f_foot, fill=(150, 155, 165))

img.save(OUT)
print("WROTE", OUT, img.size, os.path.getsize(OUT))
